"""Who a move tutor can teach (Jordan 12-06: stuck after buying Dragon Ascent - nobody could learn it; "check the other
tutor moves too").

A tutor's learners are assets/data/tm_learners.json[move] (or its "like" move) plus the Pokemon that learn it by level
(common.py _tutor_candidates). That file began as the TMs' lists (build_tms.py), so a tutor-only move had no list at
all (Aqua Tail, Heal Bell, Signal Beam, Volt Tackle...) and a TM move's list left out the Pokemon only a tutor teaches
it to (Snore, Mud-Slap, Covet...).

This finds every tutor move in the game (any event with a "tutor": {"move"} or {"choices"} in assets/data/*_area_data.json
and assets/data/town_maps.json) and adds to its list every Pokemon that learns it from a tutor in any main-series game
(PokeAPI's pokemon_moves, method "tutor"); a move with no list yet also gets the Pokemon that learn it by TM in any game
(or, with no TM either, by level or as an Egg move).
A regional form uses its species' list. It only adds, never cuts, so running it twice changes nothing. From the game folder:
    python dev/builders/build_tutor_learners.py [<PokeAPI CSV folder>]
"""
import csv
import glob
import json
import os
import sys

CSV = sys.argv[1] if len(sys.argv) > 1 else os.path.join("dev", "builders", "out", "pokeapi_csv")
LEVEL, EGG, TUTOR, MACHINE = 1, 2, 3, 4


def norm(m):
    return str(m or "").upper().replace("_", "-").replace(" ", "-")


def tutor_moves(obj, out):
    if isinstance(obj, dict):
        tu = obj.get("tutor")
        if isinstance(tu, dict):
            for m in [tu.get("move")] + list(tu.get("choices") or []):
                if m:
                    out.add(norm(m))
        for v in obj.values():
            tutor_moves(v, out)
    elif isinstance(obj, list):
        for v in obj:
            tutor_moves(v, out)


def main():
    moves = set()
    for p in glob.glob(os.path.join("assets", "data", "*_area_data.json")) + [os.path.join("assets", "data", "town_maps.json")]:
        tutor_moves(json.load(open(p, encoding="utf-8")), moves)
    rows = lambda n: csv.DictReader(open(os.path.join(CSV, n + ".csv"), encoding="utf-8"))
    name = {int(r["id"]): norm(r["identifier"]) for r in rows("moves")}
    species_of = {int(r["id"]): int(r["species_id"]) for r in rows("pokemon")}
    found = {LEVEL: {}, EGG: {}, TUTOR: {}, MACHINE: {}}
    for r in rows("pokemon_moves"):
        how, m = int(r["pokemon_move_method_id"]), name.get(int(r["move_id"]))
        if how in found and m in moves:
            sid = species_of.get(int(r["pokemon_id"]))
            if sid and sid <= 1025:
                found[how].setdefault(m, set()).add(sid)
    path = os.path.join("assets", "data", "tm_learners.json")
    learners = json.load(open(path, encoding="utf-8"))
    added = {}
    for m in sorted(moves):
        have = set(learners.get(m, ()))
        new = set(found[TUTOR].get(m, ())) | (set(found[MACHINE].get(m, ())) if not have else set())
        if not have and not new:   # (no game's tutor or TM teaches it - Orre's Lick and Meteor Mash: whoever learns it by level or as an Egg)
            new = set(found[LEVEL].get(m, ())) | set(found[EGG].get(m, ()))
        if new - have:
            added[m] = len(new - have)
            learners[m] = sorted(have | new)
    json.dump(dict(sorted(learners.items())), open(path, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"{len(moves)} tutor moves; added learners to {len(added)}: {added}")
    print("still nobody:", sorted(m for m in moves if not learners.get(m)))


if __name__ == "__main__":
    main()
