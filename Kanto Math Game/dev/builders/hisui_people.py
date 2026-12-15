"""Hisui's people (ROADMAP_HISUI step 0g / pilot, 12-01): fan-made 2D walking sheets for the live 3D Hisui, as Kalos and
Alola. Writes assets/graphics/dungeon/characters/hisui/hi_<name>.png: Essentials 4 x 4 sheets of 64 px cells (rows down, left, right,
up; columns stand, step, stand, step), an adult figure about 54 px tall (the Apotheosis pack's Wergan sheets' height, so
every hi_ sheet matches; the engine sizes hi_ people by SET_ADULT ("hi_", 54) - main card).

Sources (credited in CREDITS.md; catalogue kanto_handoff/hisui_check/APOTHEOSIS_PACK.md):
- Zender1752's DeviantArt Legends: Arceus overworld sheets saved by Jordan in pokemon-games/sources/hisui ("free use,
  credit appreciated"): JPEGs cut the way alola_people.zender does (big 3 x 4 grid on a flat colour).
- The Pokemon Legends Apotheosis Resource Pack (delusionsofgrandr; sheets by Wergan / kyledove), already Essentials
  4 x 4 PNGs in 64 px cells: copied as they are.

    python dev/builders/hisui_people.py
"""
import os
import shutil
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import alola_people as ap   # noqa: E402  (the Zender sheet cutter's helpers)

ADULT = 54

ZENDER = {
    "akari": "pokemon_legends_akari_overworld_sprite_by_zender1752_deey326-fullview.jpg",
    "adaman": "_c_pokemon_legends_arceus_adaman_ow_sprite_by_zender1752_djgc91n-fullview.jpg",
    "irida": "_c_pokemon_legends_arceus_irida_ow_sprite_by_zender1752_djgc91g-fullview.jpg",
    "volo": "_c_pokemon_legends_volo_overoworld_sprite_by_zender1752_dkp59kw-fullview.jpg",
    "rei": "pokemon_legends_rei_overworld_sprite_by_zender1752_deezppe-fullview.jpg",
}

# Jordan's 12-01 DeviantArt saves in sources/hisui (Essentials 4 x 4 PNGs, 64 px cells, shadows drawn in), named by
# Jordan from the numbered contact sheet (1-23 in file-name order).
JORDAN = {
    "tao_hua": "dm15raz", "rye": "dm15rb5", "ress": "dm15rb8", "anthe": "dm15rbe", "pesselle": "dm15rbm",
    "melli": "dm15rbr", "pearl_clan": "dm1uugk", "diamond_clan": "dm1uugu", "townsfolk_9": "dm1uugy",
    "townsfolk_10": "dm1uuh5", "townsfolk_11": "dm1uv4f", "cyllene": "dm1uv4m", "beni": "dm1uv4q-2396",
    "townsfolk_14": "dm1uv4q-b8e2", "vessa": "dm1uv4q-d59c", "townsfolk_16": "dm1uv51-302f",
    "townsfolk_17": "dm1uv51-68b5", "colza": "dm1uv54", "laventon": "dm1uv5d", "townsfolk_20": "dm1uv5l",
    "townsfolk_21": "dm1uv5r-1b12", "townsfolk_22": "dm1uv5r-4784", "townsfolk_23": "dm1uv5r-5dc7",
}

PACK = "Pokemon Legends Apotheosis Resource Pack"
APOTHEOSIS = {   # hi_ name: the pack's Characters file (Wergan's Hisui sheets first, then period townsfolk)
    "villager_m": "NPC 1_Hisui Villager_Wergan.png",
    "villager_f": "NPC 2_Hisui Villager_Wergan.png",
    "security_m": "NPC 3_Security Corps M_Wergan.png",
    "security_f": "NPC 4_Security Corps F_Wergan.png",
    "anvin": "NPC 5_Anvin_Wergan.png",
    "boy": "NPC 02.png",
    "boy_2": "NPC 02_1.png",
    "girl": "NPC 03.png",
    "woman": "NPC 04.png",
    "elder_m": "NPC 10.png",
    "elder_f": "NPC 11.png",
    "elder_m2": "NPC 21.png",
    "elder_m3": "NPC_074.png",
    "elder_f2": "NPC_076.png",
    "elder_f3": "NPC_101.png",
    "elder_m4": "trchar058.png",
    "elder_m5": "trchar059.png",
    "elder_goggles": "trchar060.png",
    "farmer": "NPC_013_Bug_Catcher.png",
    "lady": "NPC 20_Lady.png",
    "parasol": "NPC 29_Parasol Lady.png",
    "nurse": "NPC 8_Nurse.png",
}


def zender(path, out, tall=ADULT):
    """alola_people.zender's cut, with the figure scaled to `tall` px (not 44) and stood on the cell's 60th row."""
    import pygame
    im = pygame.image.load(path)
    w, h = im.get_size()
    fill = ap._mode(im, (w // 2, 0, w, h))
    colf = [sum(ap._near(im.get_at((x, y)), fill, 40) for y in range(0, h, 2)) / (h / 2) for x in range(w)]
    cols = ap._cells(colf, 3, ap._big_start(colf))
    if not cols:
        raise ValueError("%s: big grid not found" % os.path.basename(path))
    x0, x1 = cols[0][0], cols[-1][1]
    rowf = [sum(ap._near(im.get_at((x, y)), fill, 40) for x in range(x0, x1, 2)) / ((x1 - x0) / 2) for y in range(h)]
    rows = ap._cells(rowf, 4)
    if not rows:
        raise ValueError("%s: big grid rows not found" % os.path.basename(path))
    sheet = pygame.Surface((256, 256), pygame.SRCALPHA)
    order = {0: 3, 1: 0, 2: 1, 3: 2}
    for r in range(4):
        for k, c in enumerate((1, 0, 1, 2)):
            cx0, cy0 = cols[c][0] + 1, rows[r][0] + 1
            W, H = cols[c][1] - cols[c][0] - 2, rows[r][1] - rows[r][0] - 2
            bgc = ap._mode(im, (cx0, cy0, cx0 + W, cy0 + H), 1)
            if not ap._near(bgc, fill, 60):
                bgc = fill
            bg = [[False] * W for _ in range(H)]
            band = range(3)
            stack = ([(xx, d) for xx in range(W) for d in band] + [(xx, H - 1 - d) for xx in range(W) for d in band] +
                     [(d, yy) for yy in range(H) for d in band] + [(W - 1 - d, yy) for yy in range(H) for d in band])
            while stack:
                xx, yy = stack.pop()
                if 0 <= xx < W and 0 <= yy < H and not bg[yy][xx] and ap._near(im.get_at((cx0 + xx, cy0 + yy)), bgc, 48):
                    bg[yy][xx] = True
                    stack += [(xx + 1, yy), (xx - 1, yy), (xx, yy + 1), (xx, yy - 1)]
            cell = pygame.Surface((W, H), pygame.SRCALPHA)
            for yy in range(H):
                for xx in range(W):
                    if not bg[yy][xx]:
                        p = im.get_at((cx0 + xx, cy0 + yy))
                        cell.set_at((xx, yy), (p[0], p[1], p[2], 255))
            bb = cell.get_bounding_rect()
            if bb.h < 8:
                continue
            fig = cell.subsurface(bb)
            k_ = float(tall) / bb.h
            fig = pygame.transform.scale(fig, (min(64, max(1, round(bb.w * k_))), tall))
            sheet.blit(fig, (k * 64 + (64 - fig.get_width()) // 2, order[r] * 64 + 60 - tall))
    pygame.image.save(sheet, out)


def main():
    src = os.path.join(os.path.dirname(ap._sources()), "hisui")
    out = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    bad = []
    for name, f in ZENDER.items():
        try:
            zender(os.path.join(src, f), char_at(out, "hi_%s.png" % name))
        except ValueError as e:
            bad.append(str(e))
    for name, pre in JORDAN.items():
        hits = sorted(f for f in os.listdir(src) if f.startswith(pre) and f.endswith(".png"))
        if len(hits) != 1:
            bad.append("%s: %d files start %s" % (name, len(hits), pre))
            continue
        shutil.copyfile(os.path.join(src, hits[0]), char_at(out, "hi_%s.png" % name))
    for name, f in APOTHEOSIS.items():
        shutil.copyfile(os.path.join(src, PACK, "Characters", f), char_at(out, "hi_%s.png" % name))
    import hisui_zisu   # (Zisu: sheet 16 with red hair and a big ponytail, Jordan 12-01)
    hisui_zisu.zisu(char_at(out, "hi_zisu.png"))
    import hisui_recolour   # (Kamado: Jordan's template, colours swapped, 12-01)
    hisui_recolour.main(out)
    import hisui_wardens   # (the ten wardens from the clan bases 7 / 8, Jordan 12-01)
    hisui_wardens.main()
    import hisui_gemini   # (Jordan's own Gemini sheets, 12-08: Kamado, Mai, Arezu, Choy - over the older stand-ins above)
    hisui_gemini.main(out)
    import hisui_drawn   # (12-09: the requests' people, wardens and Miss Fortune sisters drawn Gen 5 from Jordan's pictures - last, so these win)
    hisui_drawn.main(out)
    print("wrote %d Zender + Jordan's + %d Apotheosis sheets%s" % (len(ZENDER) + len(JORDAN) - len(bad), len(APOTHEOSIS),
                                                        ("; failed: " + "; ".join(bad)) if bad else ""))


if __name__ == "__main__":
    main()
