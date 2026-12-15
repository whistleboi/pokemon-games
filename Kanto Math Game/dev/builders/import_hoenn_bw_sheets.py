"""Hoenn's people in the Black 2 style (Jordan 12-10: "swap these in for our older style sprites"): WesleyFG's
"Hoenn People OW in BW style" page (sources/hoenn/hoenn trainers as BW.png, DeviantArt ~WesleyFG) cut into Black 2-layout
walking sheets - 128x192, 4x4 frames of 32x48, rows down/left/right/up, columns stand/step/stand/step - saved as
assets/graphics/dungeon/characters/hoenn/g5_hoenn_<who>.png.

The page: panels of a big picture and a 4x4 grid of frames (32 px apart across, 37 down); the Gym Leaders', Elite Four's and
Juan's panels have standing frames only (copied into the step columns), Tate and Liza share one panel (Tate's frames in
the first column, Liza's down and up in the second). The page's background, panel borders (the shadow colour too) and
pure-white border lines are cleared; every frame keeps its own offset; feet stand at row 47 as Black 2's (46 when a step
frame reaches lower); loose specks of a neighbouring frame are dropped.

Which old sheet each one replaces: src/core/sprite_paths.SWAP (em_<n> -> g5_hoenn_<who>); the trainer classes Emerald
drew with a shared sheet get their own through dungeon_sprites.json trainers_HOENN.

    python -I dev/builders/import_hoenn_bw_sheets.py [<page>]
"""
import os
import sys

import numpy as np
from PIL import Image

PAGE = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Dad\Games\Python Games\pokemon-games\sources\hoenn\hoenn trainers as BW.png"
OUT = os.path.join("assets", "graphics", "dungeon", "characters", "hoenn")
CLEAR = ((218, 228, 217), (139, 138, 154), (255, 255, 255))   # (background, border = shadow, border white; sprites' white is 248)

# The page's panels in reading order (0-94) -> sheet name; "s": standing frames only; panels left out have no Hoenn sheet
# of ours to replace yet (kept for later: see ROADMAP_SPRITES.md).
NAMES = {0: "brendan", 1: "may", 2: "youngster", 3: "tuber_m", 4: "picnicker", 5: "camper", 6: "twins", 7: "school_kid_m",
         10: "parasol_lady", 11: "aroma_lady", 15: "cameraman", 16: "lady", 17: "ranger_m", 18: "ranger_f", 19: "beauty",
         23: "fisherman", 24: "bug_maniac", 25: "hiker", 27: "bug_catcher", 30: "cyclist_f", 31: "cyclist_m", 32: "rich_boy",
         33: "dragon_tamer", 34: "pokefan_f", 35: "swimmer_f", 36: "swimmer_m", 37: "gentleman", 38: "black_belt",
         39: "ruin_maniac", 40: "psychic_f", 41: "psychic_m", 42: "collector", 43: "pokemaniac", 44: "bird_keeper",
         46: "runner_m", 48: "battle_girl", 49: "guitarist", 50: "expert_f", 51: "kindler", 52: "pokefan_m", 53: "sailor",
         54: "expert_m", 55: "hex_maniac", 56: "magma_grunt_m", 57: "magma_grunt_f", 59: "tabitha", 60: "maxie",
         61: "aqua_grunt_f", 62: "aqua_grunt_m", 63: "matt", 64: "archie", 65: "shelly", 66: "roxanne", 67: "brawly",
         68: "wattson", 69: "flannery", 70: "norman", 71: "winona", 72: "tate", 73: "juan", 74: "sidney", 75: "phoebe",
         76: "glacia", 77: "drake", 78: "steven", 79: "wallace", 82: "cook", 94: "wally"}


def components(mask):
    """Bounding boxes (y1, y2, x1, x2, pixels) of the 8-connected sprite pieces."""
    h, w = mask.shape
    seen = np.zeros_like(mask)
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        st = [(y0, x0)]
        seen[y0, x0] = True
        y1 = y2 = y0
        x1 = x2 = x0
        n = 0
        while st:
            y, x = st.pop()
            n += 1
            y1, y2, x1, x2 = min(y1, y), max(y2, y), min(x1, x), max(x2, x)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    a, b = y + dy, x + dx
                    if 0 <= a < h and 0 <= b < w and mask[a, b] and not seen[a, b]:
                        seen[a, b] = True
                        st.append((a, b))
        out.append((int(y1), int(y2) + 1, int(x1), int(x2) + 1, n))
    return out


def panels(comps):
    """Each panel's first-column centre and its four rows' standing baselines, and whether it has step frames."""
    found = []
    for pc in range(4):
        x0 = pc * 204
        col = sorted([c for c in comps if c[4] > 60 and 74 <= (c[2] + c[3]) / 2 - x0 <= 96 and 14 <= c[1] - c[0] <= 44],
                     key=lambda c: c[1])
        used = set()
        for i in range(len(col)):
            if i in used:
                continue
            chain = [i]
            while True:
                nxt = [j for j, d in enumerate(col) if j not in chain and 33 <= d[1] - col[chain[-1]][1] <= 41]
                if not nxt:
                    break
                chain.append(nxt[0])
            if len(chain) >= 4:
                chain = chain[:4]
                used.update(chain)
                rows = [col[j] for j in chain]
                full = any(c[4] > 60 and 108 <= (c[2] + c[3]) / 2 - x0 <= 126 and abs(c[1] - rows[0][1]) <= 4 for c in comps)
                found.append({"x0": x0, "cx": sum((r[2] + r[3]) / 2 for r in rows) / 4 - x0, "base": [r[1] for r in rows],
                              "full": full})
    found.sort(key=lambda p: (p["base"][0] // 60, p["x0"]))
    return found


def clean(f):
    """A frame with loose specks (pieces under 8 pixels: a neighbouring frame's edge) cleared."""
    for y1, y2, x1, x2, n in components(f[..., 3] > 0):
        if n < 8:
            box = f[y1:y2, x1:x2]
            box[..., 3] = 0
    return f


def sheet(rgba, cx0, base, cols):
    """A 128x192 sheet; cols[r][k] = the page column (0-3) to take row r's frame k from."""
    fr = {}
    for r, b in enumerate(base):
        for k in range(4):
            x = int(round(cx0 + 32 * cols[r][k] - 16))
            fr[r, k] = clean(rgba[b - 35:b + 4, x:x + 32].copy())
    low = max(np.nonzero(f[..., 3].any(1))[0].max() - 35 for f in fr.values() if f[..., 3].any())
    tb = 47 if low <= 0 else 48 - low
    out = np.zeros((192, 128, 4), np.uint8)
    top = tb - 35
    for (r, k), f in fr.items():
        cell = out[r * 48:(r + 1) * 48, k * 32:(k + 1) * 32]
        src = f[max(0, -top):max(0, -top) + min(48, top + 39) - max(0, top)]
        dst = cell[max(0, top):min(48, top + 39)]
        m = src[..., 3] > 0
        dst[m] = src[m]
    return Image.fromarray(out, "RGBA")


def main():
    a = np.array(Image.open(PAGE).convert("RGB")).astype(int)
    clear = np.zeros(a.shape[:2], bool)
    for c in CLEAR:
        clear |= (a == c).all(-1)
    rgba = np.dstack([a, np.where(clear, 0, 255)]).astype(np.uint8)
    found = panels(components(~clear))
    assert len(found) == 95, len(found)
    os.makedirs(OUT, exist_ok=True)
    for i, name in NAMES.items():
        p = found[i]
        cx0 = p["x0"] + p["cx"]
        walk = [[0, 1, 2, 3]] * 4 if p["full"] and i != 72 else [[0, 0, 0, 0]] * 4
        sheet(rgba, cx0, p["base"], walk).save(os.path.join(OUT, f"g5_hoenn_{name}.png"))
        if i == 72:   # (Liza: the second column's down and up frames; the side views are the twins' shared ones)
            sheet(rgba, cx0, p["base"], [[1] * 4, [0] * 4, [0] * 4, [1] * 4]).save(os.path.join(OUT, "g5_hoenn_liza.png"))
    print(len(NAMES) + 1, "sheets ->", OUT)


if __name__ == "__main__":
    main()
