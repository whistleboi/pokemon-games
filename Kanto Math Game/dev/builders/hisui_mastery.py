"""Legends: Arceus's move mastery levels (Hisui canon gaps G8, 12-15): the game's learnset file (bin/pml/waza_oboe/
waza_oboe_total.wazaoboe, pkNX's LearnsetMeta: each species' Arceus list of {Level, LevelMaster, Move}) ->
assets/data/hisui_mastery.json {species id: {MOVE-NAME: the level it's mastered at}} for src/world/hisui_styles.py.
A species' forms are merged (the lowest level wins). Move names as our moves are keyed (lower case, hyphens).

    python dev/builders/hisui_mastery.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hisui_craft_ui as _ui   # noqa: E402  (finds kanto_handoff/hisui_rom_tools)

OUT = os.path.join(_ui.GAME, "assets", "data", "hisui_mastery.json")


def key(name):
    return re.sub(r"[^a-z0-9-]", "", str(name).lower().replace(" ", "-"))


def main():
    tools = _ui._tools()
    sys.path.insert(0, tools)
    import fbs, pltext   # noqa: E402
    data = open(os.path.join(tools, "cache", "romfs", "bin", "pml", "waza_oboe", "waza_oboe_total.wazaoboe"), "rb").read()
    names = pltext.lines("common/wazaname")
    out = {}
    for row in fbs.Schemas().read(data, "Learnset")["Table"]:
        sid = str(row["Species"])
        for e in row.get("Arceus") or []:
            m = key(names[e["Move"]])
            if m and int(e["LevelMaster"]) > 0:   # (0: a form's row with no level of its own)
                cur = out.setdefault(sid, {})
                cur[m] = min(cur.get(m, 999), int(e["LevelMaster"]))
    out = {k: out[k] for k in sorted(out, key=int) if out[k]}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"), sort_keys=False)
    print("%d species -> %s" % (len(out), os.path.relpath(OUT, _ui.GAME)))


if __name__ == "__main__":
    main()
