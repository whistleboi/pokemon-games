"""Egg moves and wild held items (12-13, Jordan's canon-gap cards): from Pokemon Revival's PBS pokemon.txt (Pokemon
Essentials v21 with the Gen 9 pack: each species' EggMoves and WildItemCommon / Uncommon / Rare, the games' own lists).
Only our species (by name), our moves and our items are kept: a fan-made species, a move or an item our game doesn't
have is left out.

Writes assets/data/egg_moves_wild_items.json:
    {"egg_moves": {"1": ["CURSE", "INGRAIN", ...]},              (our move names, as moves.json)
     "wild_items": {"25": {"common": "ORAN_BERRY", "uncommon": null, "rare": "LIGHT_BALL"}}}   (our item keys)

Run from the game folder:
    python dev/builders/import_egg_moves_wild_items.py [<Revival PBS folder>]
"""
import json
import os
import re
import sys

sys.path.insert(0, os.getcwd())
PBS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    "..", "..", "sources", "Revival CH3 ENG 1.11", "Revival CH3 ENG 1.11", "PBS")
if not os.path.isdir(PBS):   # (from a worktree: the sources folder sits beside the repo)
    here = os.path.abspath(os.getcwd())
    while here and not os.path.isdir(os.path.join(here, "sources")):
        up = os.path.dirname(here)
        here = None if up == here else up
    PBS = os.path.join(here or "", "sources", "Revival CH3 ENG 1.11", "Revival CH3 ENG 1.11", "PBS")
OUT = os.path.join("assets", "data", "egg_moves_wild_items.json")
# Items Essentials lists that the games never give a wild one: Zacian's / Zamazenta's Rusted Sword and Shield are story
# items (held, they turn it into its Crowned form - the Slumbering Weald's Pokemon in the mist would be Crowned)
NOT_WILD = {"RUSTEDSWORD", "RUSTEDSHIELD"}


def squash(name):
    return re.sub(r"[^A-Z0-9]", "", str(name).upper().replace("♀", "F").replace("♂", "M"))


def read_pbs(path):
    """{SECTION: {key: value}} for pokemon.txt."""
    out, cur = {}, None
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\n")
            m = re.match(r"^\[(.+)\]\s*$", line)
            if m:
                cur = out.setdefault(m.group(1).strip(), {})
                continue
            if cur is None or "=" not in line or line.startswith("#"):
                continue
            k, v = line.split("=", 1)
            cur[k.strip()] = v.strip()
    return out


def our_items():
    from src.pokemon import items as it, cases
    keys = set()
    for table in ("MEDICINE", "BATTLE", "FIELD", "HELD", "VITAMINS", "VALUABLES", "ABILITY_ITEMS", "APRICORNS", "MORE_ITEMS",
                  "PP_ITEMS", "BERRY_TEXT", "STORY_TEXT"):
        keys |= set(getattr(it, table, {}) or {})
    keys |= set(getattr(cases, "STONES", ()) or ())
    out = {squash(k): k for k in keys}
    # (items our game knows by describe() only, or by an older name: Farfetch'd's Leek is our STICK)
    for pbs, ours in {"LEEK": "STICK", "SHEDSHELL": "SHED_SHELL", "ELECTRICSEED": "ELECTRIC_SEED", "GRASSYSEED": "GRASSY_SEED",
                      "MISTYSEED": "MISTY_SEED", "PSYCHICSEED": "PSYCHIC_SEED", "DRAGONSCALE": "DRAGON_SCALE",
                      "OVALSTONE": "OVAL_STONE", "SACREDASH": "SACRED_ASH", "PRETTYFEATHER": "PRETTY_FEATHER"}.items():
        if it.known(ours):
            out[pbs] = ours
    return out


def main():
    names = json.load(open(os.path.join("assets", "data", "pokemon_names.json"), encoding="utf-8"))
    ids = {squash(v.replace("-f", "f").replace("-m", "m")): k for k, v in names.items()}
    ids.update({squash(v): k for k, v in names.items()})
    ids.update({"NIDORANFE": "29", "NIDORANMA": "32"})   # (Essentials' NIDORANfE / NIDORANmA)
    moves = {squash(k): k for k in json.load(open(os.path.join("assets", "data", "moves.json"), encoding="utf-8"))}
    items = our_items()
    data = read_pbs(os.path.join(PBS, "pokemon.txt"))
    egg, wild, missing = {}, {}, {"moves": set(), "items": set()}
    for key, d in data.items():
        sid = ids.get(squash(key))
        if not sid or "," in key:
            continue
        em = []
        for mv in filter(None, (d.get("EggMoves") or "").split(",")):
            ours = moves.get(squash(mv))
            if ours:
                em.append(ours)
            else:
                missing["moves"].add(mv)
        if em:
            egg[sid] = sorted(set(em))
        slots = {}
        for slot in ("Common", "Uncommon", "Rare"):
            raw = (d.get("WildItem" + slot) or "").split(",")[0].strip()
            if raw and squash(raw) in NOT_WILD:
                continue
            if raw:
                ours = items.get(squash(raw))
                if ours:
                    slots[slot.lower()] = ours
                else:
                    missing["items"].add(raw)
        if slots:
            wild[sid] = {s: slots.get(s) for s in ("common", "uncommon", "rare")}
    order = lambda d: {k: d[k] for k in sorted(d, key=int)}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"egg_moves": order(egg), "wild_items": order(wild)}, f, indent=0, separators=(",", ":"))
        f.write("\n")
    print(f"{len(egg)} species with egg moves, {len(wild)} with wild items -> {OUT}")
    print("left out (not in our game): moves", sorted(missing["moves"])[:40], "items", sorted(missing["items"])[:60])


if __name__ == "__main__":
    main()
