"""Hisui's crafting materials for the game (canon gaps G4, 12-14): dev/builders/town_maps/hisui_materials.json (made from
Jordan's Legends: Arceus file by kanto_handoff/hisui_rom_tools/plmaterials.py) -> assets/data/hisui_materials.json, with
the game's item names turned into our item keys (those the game knows: src/pokemon/items.py):

- "drops": {species (or "species_form"): [[item, %, rare item, %], alpha's [...] or null]} - what a wild Pokemon knocked
  out leaves (src/world/hisui_craft.py drops).
- "spots": {map key: {"x,y": item}} - the materials lying in the field (src/world/hisui_craft.py field), back each day.

    python dev/builders/hisui_materials.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))


def _evolve_items():
    """Items Pokemon evolve with (assets/data/pokemon_levels.json: the Oval Stone, the Reaper Cloth...): items here too."""
    raw = open(os.path.join(HERE, "..", "..", "assets", "data", "pokemon_levels.json"), encoding="utf-8").read()
    return set(re.findall(r'"([A-Z][A-Z_]+_(?:STONE|CLOTH|AUGURITE|COAT|CLAW|FANG|CORD|DISC|PROTECTOR|BLOCK))"', raw))


EVOLVE = _evolve_items()


def key_of(name):
    """The game's item name -> our key ("King's Leaf" -> KINGS_LEAF, "Exp. Candy M" -> EXP_CANDY_M)."""
    return re.sub(r"[^A-Z0-9]+", "_", str(name).upper().replace("'", "").replace("’", "")).strip("_")


def main():
    from src.pokemon import items
    src = json.load(open(os.path.join(HERE, "town_maps", "hisui_materials.json"), encoding="utf-8"))
    unknown = set()

    def ok(name):
        k = key_of(name)
        if not name or name == "None":
            return None
        if items.known(k) or k in items.MATERIALS or k in EVOLVE:
            return k
        unknown.add(name)
        return None

    def row(t):
        if not t:
            return None
        a, b = ok(t[0]), ok(t[2])
        return [a, int(t[1]) if a else 0, b, int(t[3]) if b else 0] if (a or b) else None
    drops = {}
    for sp, e in src["drops"].items():
        d, a = row(e.get("drop")), row(e.get("alpha"))
        if d or a:
            drops[sp] = [d, a]
    spots = {}
    maps = json.load(open(os.path.join(HERE, "..", "..", "assets", "data", "town_maps.json"), encoding="utf-8"))
    for m, x, y, name in src["spots"]:
        k = ok(name)
        if "HISUI_" + m in maps:   # (the plain name is Sinnoh's: the lakes, Solaceon Ruins, Wayward Cave - 12-15)
            m = "HISUI_" + m
        if k:
            spots.setdefault(m, {})["%d,%d" % (x, y)] = k
    out = {"source": "dev/builders/hisui_materials.py <- plmaterials.py (Legends: Arceus poke_misc / poke_drop_item / "
                     "placement item.bin)", "drops": drops, "spots": spots}
    p = os.path.join(HERE, "..", "..", "assets", "data", "hisui_materials.json")
    json.dump(out, open(p, "w", encoding="utf-8", newline="\n"), separators=(",", ":"), sort_keys=True)
    print("%d drops, %d spots on %d maps; not items here: %s" % (len(drops), sum(map(len, spots.values())), len(spots),
                                                                  sorted(unknown)))


if __name__ == "__main__":
    main()
