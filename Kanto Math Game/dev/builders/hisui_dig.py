"""Ursaluna's dig loot from Legends: Arceus's own table (Hisui canon gaps G1b, 12-15) -> assets/data/hisui_dig.json.

bin/field/search_item/search_item_set.bin (kanto_handoff/hisui_rom_tools/cache/romfs): 13 sets, each a name and three
parallel lists - rate (out of 100), item (PLA's item number, names from common/itemname), how many. Each area's dig spots
(content/areas/ha_areaNN.json "search_items" Field_03) name their set: Obsidian common_01, Crimson common_02, Cobalt
common_03, Coronet common_04, Alabaster common_01_snow. Saved: {set: [[ITEM_KEY, rate, count], ...]} for the sets in use.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "..", "kanto_handoff", "hisui_rom_tools"))
for up in range(8):
    t = os.path.join(HERE, *([".."] * up), "kanto_handoff", "hisui_rom_tools")
    if os.path.isdir(t):
        TOOLS = os.path.normpath(t)
        break
OUT = os.path.join(HERE, "..", "..", "assets", "data", "hisui_dig.json")
USED = ("common_01", "common_02", "common_03", "common_04", "common_01_snow")


def read_sets(path):
    b = open(path, "rb").read()
    u32 = lambda p: struct.unpack_from("<I", b, p)[0]
    i32 = lambda p: struct.unpack_from("<i", b, p)[0]

    def fields(t):
        vt = t - i32(t)
        n = (struct.unpack_from("<H", b, vt)[0] - 4) // 2
        return [struct.unpack_from("<H", b, vt + 4 + 2 * i)[0] for i in range(n)]

    def s(p):
        p += u32(p)
        return b[p + 4:p + 4 + u32(p)].decode()

    def vec(p):
        p += u32(p)
        return [i32(p + 4 + 4 * i) for i in range(u32(p))]
    root = u32(0)
    vp = root + fields(root)[0]
    vp += u32(vp)
    out = {}
    for k in range(u32(vp)):
        e = vp + 4 + 4 * k
        t = e + u32(e)
        fo = fields(t)
        out[s(t + fo[0])] = list(zip(vec(t + fo[2]), vec(t + fo[1]), vec(t + fo[3])))   # (item, rate, count)
    return out


def main():
    sys.path.insert(0, TOOLS)
    import pltext
    names = pltext.lines("common/itemname")
    sets = read_sets(os.path.join(TOOLS, "cache", "romfs", "bin", "field", "search_item", "search_item_set.bin"))
    key = lambda i: names[i].upper().replace(" ", "_").replace("'", "").replace("-", "_")
    data = {n: [[key(i), r, c] for i, r, c in sets[n]] for n in USED}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    for n, rows in data.items():
        print(n, sum(r for _, r, _ in rows), rows)


if __name__ == "__main__":
    main()
