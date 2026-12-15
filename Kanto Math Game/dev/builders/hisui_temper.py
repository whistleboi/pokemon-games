"""Legends: Arceus's temperaments (Hisui canon gaps G10b, 12-15): the game's own poke_ai.bin (pkNX's PokeAIArchive: each
species and form's Behavior1, e.g. "group_leader_wild_poke_coward_lv1") -> assets/data/hisui_temper.json
{our id: "skittish" | "aggressive" | "calm"} for src/world/hisui_temper.py. "coward" = skittish, "warlike" = aggressive,
"mild" = calm (a "mild ... to_warlike" one is calm till it's crossed - calm here, nothing on our maps crosses it).

    python dev/builders/hisui_temper.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hisui_craft_ui as _ui   # noqa: E402
import hisui_wild              # noqa: E402

OUT = os.path.join(_ui.GAME, "assets", "data", "hisui_temper.json")


def kind(behaviour):
    b = str(behaviour or "")
    head = b.split("_to_")[0]
    if "coward" in head:
        return "skittish"
    if "warlike" in head:
        return "aggressive"
    return "calm"


def main():
    tools = _ui._tools()
    sys.path.insert(0, tools)
    import fbs   # noqa: E402
    d = open(os.path.join(tools, "cache", "romfs", "bin", "pokemon", "data", "poke_ai.bin"), "rb").read()
    hisuian = hisui_wild._forms()
    out = {}
    for row in fbs.Schemas().read(d, "PokeAIArchive")["Table"]:
        if row.get("IsAlpha"):
            continue
        sid = str(hisui_wild.our_id(row["Species"], row.get("Form"), hisuian))
        out.setdefault(sid, kind(row.get("Behavior1")))
    out = {k: out[k] for k in sorted(out, key=int)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    from collections import Counter
    print(len(out), "species", dict(Counter(out.values())), "->", os.path.relpath(OUT, _ui.GAME))


if __name__ == "__main__":
    main()
