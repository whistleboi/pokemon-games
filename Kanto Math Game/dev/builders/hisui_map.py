"""Hisui's region map (Jordan 12-15), all from Legends: Arceus's own map screen (kanto_handoff/hisui_rom_tools reads the
files): the painting of the whole region with its seven lands' outlines and the clouds over the ones not open yet
(appli/map.gfpak map_top_00, world_map_attribute.bin), each land's survey map (map_lmap_pic_l_NN) and the map's icons.

Writes assets/graphics/region_maps/hisui/*.jpg|png and, in assets/data/map_points.json, "views" / "region_maps" HISUI
(every area on the painting) and "lands" HISUI (per land: its picture, its areas, and where each walked map's first tile
is, so the marker stands on your own tile; src/states/hisui_map.py draws it).

A land's map is 512 x 512 of our tiles (2 m each) in lands 1-5; Jubilife's and the Ancient Retreat's pictures show a
part of theirs (FRAME: first tile x, y and how many tiles across; Jubilife's fitted on its rivers, 12-15, the
Retreat's on its clearing). A map with no place of its own there (a lake's cavern, a temple's floors) is at its door.

    python dev/builders/hisui_map.py
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

TOOLS = os.path.join("..", "..", "..", "..", "..", "kanto_handoff", "hisui_rom_tools")
if not os.path.isdir(TOOLS):   # (run in the main checkout, not a worktree)
    TOOLS = os.path.join("..", "kanto_handoff", "hisui_rom_tools")
sys.path.insert(0, TOOLS)
import bntx  # noqa: E402
import gfpak  # noqa: E402

ROM = os.path.join(TOOLS, "cache", "romfs", "bin")
OUT = os.path.join("assets", "graphics", "region_maps", "hisui")
REL = "graphics/region_maps/hisui/"
SIZE = 1024
LANDS = [("Jubilife Village", "05_05", 3), ("Obsidian Fieldlands", "00", 5), ("Crimson Mirelands", "01", 8),   # (name, picture, its number
         ("Cobalt Coastlands", "02", 7), ("Coronet Highlands", "03", 4), ("Alabaster Icelands", "04", 6),      #  in world_map_attribute.bin)
         ("Ancient Retreat", "06", 9)]
FRAME = {0: (166, 195, 151), 6: (234.7, 233.5, 46)}
SUMMIT = ("TEMPLE_STAIRWAY", "TEMPLE_STAIRWAY_TOP", "TEMPLE_OF_SINNOH_SKY")
ICONS = {"mine": "you", "cmp": "camp", "dungeon": "cave", "mine_gmap": "you_far", "alpha": "ring"}


def sarc(b):
    """{texture name: RGBA} of every picture in a layout archive."""
    head, data = struct.unpack_from("<H", b, 4)[0], struct.unpack_from("<I", b, 0xC)[0]
    out = {}
    for j in range(struct.unpack_from("<H", b, head + 6)[0]):
        _h, _a, s, e = struct.unpack_from("<4I", b, head + 12 + 16 * j)
        if b[data + s:data + s + 4] == b"BNTX":
            for t in bntx.read(b[data + s:data + e]):
                if t.get("rgba") is not None:
                    out[t["name"].split("^")[0]] = Image.fromarray(t["rgba"])
    return out


def place(cover, world, near):
    """Where a cloud cover sits on the painting: the spot where its land under the clouds matches best."""
    best = None
    for step, reach in ((8, 64), (2, 10), (1, 2)):
        cx, cy = best[1:] if best else (near[0] - cover.width // 2, near[1] - cover.height // 2)
        a = np.asarray(cover).astype(int)[::4, ::4]
        solid = a[..., 3] > 240
        best = None
        for y in range(cy - reach, cy + reach + 1, step):
            for x in range(cx - reach, cx + reach + 1, step):
                w = np.zeros(a.shape[:2] + (3,), int)
                part = world[max(0, y):y + cover.height, max(0, x):x + cover.width]
                full = np.zeros((cover.height, cover.width, 3), int)
                full[max(0, -y):max(0, -y) + part.shape[0], max(0, -x):max(0, -x) + part.shape[1]] = part
                w = full[::4, ::4][:a.shape[0], :a.shape[1]]
                d = np.minimum(np.abs(w - a[..., :3]).sum(2), 60)[solid].mean()
                if best is None or d < best[0]:
                    best = (d, x, y)
    return best


def main():
    os.makedirs(OUT, exist_ok=True)
    pack = gfpak.GFPack(os.path.join(ROM, "archive", "appli", "map.gfpak"))
    top, bg = sarc(pack.read(24)), sarc(pack.read(16))
    world = top["map_pic_00"].convert("RGB")
    world.save(os.path.join(OUT, "hisui.jpg"), quality=90)
    att = np.frombuffer(open(os.path.join(ROM, "appli", "map", "data", "world_map_attribute.bin"), "rb").read()[8:], np.uint8).reshape(1080, 1920)
    look = np.zeros_like(att)
    for i, (_n, _p, num) in enumerate(LANDS):
        look[att == num] = i + 1
    Image.fromarray(look[::4, ::4]).save(os.path.join(OUT, "lands.png"))   # (each pixel's land + 1, a quarter of the painting)
    icons = sarc(open(os.path.join(ROM, "appli", "map", "icon_texture", "map_icon_texture_dummy.arc"), "rb").read())
    for k, name in ICONS.items():
        im = icons[f"map_icon_{k}_00"]
        im.crop(im.getbbox()).save(os.path.join(OUT, f"icon_{name}.png"))
    paper = Image.new("RGB", (SIZE, SIZE))
    tile = bg["map_bg_pattern_00"].convert("RGB")
    for x in range(0, SIZE, tile.width):
        for y in range(0, SIZE, tile.height):
            paper.paste(tile, (x, y))

    geo = json.load(open("dev/builders/town_maps/hisui_geo.json", encoding="utf-8"))
    prog = json.load(open("assets/data/hisui_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
    maps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    maps = maps.get("towns", maps)
    key_of = {g: ("HISUI_" + g if "HISUI_" + g in prog else g) for g in geo}
    key_of["JUBILIFE_VILLAGE"] = "HISUI_JUBILIFE"
    lands = [{"name": n, "file": f"{REL}land{i}.jpg", "points": {}, "maps": {}} for i, (n, _p, _a) in enumerate(LANDS)]
    for g, v in geo.items():
        key = key_of[g]
        if key not in prog or not v["area"][3:].replace("area0", "").isdigit():
            continue
        i = int(v["area"][-1])
        fx, fy, n = FRAME.get(i, (0, 0, 512))
        x0, y0 = v["origin"]
        want = prog[key]["route_name"].split(" (")[0].lower()
        named = [(p["x"], p["y"]) for p in v["places"] if p["name"].lower() == want and 0 <= p["x"] < v["w"] and 0 <= p["y"] < v["h"]]
        open_ = [(x, y) for y, r in enumerate(v["rows"]) for x, c in enumerate(r) if c not in "co"]
        open_ = open_ or [(x, y) for y, r in enumerate(v["rows"]) for x, c in enumerate(r)]   # (a sea map: its middle)
        mid = named[0] if named else tuple(sum(q) / len(open_) for q in zip(*open_))
        at = min(open_, key=lambda t: (t[0] - mid[0]) ** 2 + (t[1] - mid[1]) ** 2)
        k = SIZE / n
        lands[i]["points"][key] = [round((x0 + at[0] + .5 - fx) * k), round((y0 + at[1] + .5 - fy) * k)]
        lands[i]["maps"][key] = [round((x0 - fx) * k, 1), round((y0 - fy) * k, 1), round(k, 3)]   # (its first tile, pixels a tile)
    left = [k for k in prog if not any(k in l["points"] for l in lands)]
    at_top = next(l for l in lands if "TEMPLE_OF_SINNOH" in l["points"])
    for key in SUMMIT:   # (up the Temple of Sinnoh's stairs: its story takes you there)
        at_top["points"][key] = list(at_top["points"]["TEMPLE_OF_SINNOH"])
        left.remove(key)
    while left:   # (each at its door on a map that has a place)
        for key in left:
            hit = None
            for l in lands:
                for out, (ox, oy, k) in l["maps"].items():
                    letters = {c for c, t in (maps.get(out) or {}).get("exits", {}).items() if t == key}
                    cells = [(x, y) for y, r in enumerate((maps.get(out) or {}).get("art", [])) for x, c in enumerate(r) if c in letters]
                    if cells and not hit:
                        x, y = cells[len(cells) // 2]
                        hit = l, [round(ox + (x + .5) * k), round(oy + (y + .5) * k)]
            if not hit:   # (a floor further in: where the floor it opens from is)
                for l in lands:
                    for out, p in l["points"].items():
                        if not hit and (key in (maps.get(out) or {}).get("exits", {}).values() or out in (maps.get(key) or {}).get("exits", {}).values()):
                            hit = l, list(p)
            if hit:
                hit[0]["points"][key] = hit[1]
                break
        else:
            print("no place for", left)
            break
        left = [k for k in left if k != key]

    whole, arr = {}, np.asarray(world).astype(int)
    for i, (l, (_n, pic, num)) in enumerate(zip(lands, LANDS)):
        im = Image.fromarray(bntx.read(open(os.path.join(ROM, "appli", "map", "map_texture", f"map_lmap_pic_l_{pic}.bntx"), "rb").read())[0]["rgba"])
        im = im.resize((SIZE, SIZE), Image.LANCZOS)
        sheet = paper.copy()
        sheet.paste(im, (0, 0), im)
        sheet.save(os.path.join(OUT, f"land{i}.jpg"), quality=88)
        ys, xs = np.nonzero(att == num)
        x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
        mx, my = int(xs.mean()), int(ys.mean())
        l["mid"] = [mx, my]
        for key, (x, y) in l["points"].items():
            px, py = x0 + (x1 - x0) * min(1, max(0, x / SIZE)), y0 + (y1 - y0) * min(1, max(0, y / SIZE))
            while att[round(py) // 4 * 4, round(px) // 4 * 4] != num:   # (inside its land's outline)
                px, py = px + (mx - px) * .05, py + (my - py) * .05
            whole[key] = [round(px), round(py)]
        cover = top.get(f"map_mmask_0{i - 1}" if i < 6 else "map_mmask_06") if i > 1 else None
        if cover is not None:
            d, x, y = place(cover, arr, (mx, my))
            print(l["name"], "clouds at", x, y, "off by", round(d, 1))
            cover.save(os.path.join(OUT, f"cover{i}.png"))
            l["cover"] = [x, y]
    path = "assets/data/map_points.json"
    raw = open(path, encoding="utf-8", newline="").read()
    data = json.loads(raw)
    data["views"]["HISUI"] = list(data["views"]["SINNOH"])   # (its own map is always there: only so the view is known)
    data["region_maps"]["HISUI"] = {"file": REL + "hisui.jpg", "points": whole}
    data["lands"] = {"HISUI": lands}
    out = json.dumps(data, ensure_ascii=False, indent=1)
    if raw.endswith("\n"):
        out += "\n"
    with open(path, "w", encoding="utf-8", newline="\r\n" if "\r\n" in raw else "\n") as f:
        f.write(out)
    print(sum(len(l["points"]) for l in lands), "of", len(prog), "areas placed;", {l["name"]: len(l["points"]) for l in lands})


if __name__ == "__main__":
    main()
