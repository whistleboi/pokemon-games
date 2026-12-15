"""Legends: Arceus's research tasks (Hisui canon gaps G11, 12-15): the game's own task table
(bin/appli/pokedex/res_table/pokedex_research_task_table.bin, pkNX's PokedexResearchTable) and rank table
(pokedex_rank_table.bin) -> assets/data/hisui_research.json for src/world/hisui_research.py:

  "ranks": research points each star needs (0, 500, ... 60,000),
  "tasks": {national species: [[kind, what, [goals...], points per goal], ...]} in the game's order,
  "quests": {national species: our request number} (the 18 "Investigated ..." tasks: PLA's own request for it),
  "labels": the game's own task lines (common/pokedex 63-121) by kind, "time:<part>" and "quest:<species>".

Kinds are PKHeX's names for the game's task numbers (PokedexResearchTaskType8a); "what" is the move (UseMove, our move
key), the move type (DefeatWithMoveType) or the time of day (CatchAtTime: morning / midday / evening / night /
daylight, the game's own task lines 82-86), else null. A goal's points are the file's single + bonus points (Bulbapedia:
10, or 20 for the double-arrow tasks; Arceus 100); a goal is worth points / 10 research levels.

    python dev/builders/hisui_research.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hisui_craft_ui as _ui   # noqa: E402  (finds kanto_handoff/hisui_rom_tools)
from hisui_mastery import key   # noqa: E402  (move names as our moves are keyed)

OUT = os.path.join(_ui.GAME, "assets", "data", "hisui_research.json")
KINDS = ("catch", "use_move", "defeat_with_type", "defeat", "evolve", "catch_alpha", "catch_large", "catch_small",
         "catch_heavy", "catch_light", "catch_at_time", "catch_sleeping", "catch_in_air", "catch_unseen", "give_food",
         "stun_with_items", "scare_with_scatter_bang", "lure_with_pokeshi", "strong_style", "agile_style",
         "leap_from_trees", "leap_from_leaves", "leap_from_snow", "leap_from_ore", "leap_from_tussocks", "forms",
         "part_of_arceus", "species_quest")
TYPES = ("NORMAL", "FIGHTING", "FLYING", "POISON", "GROUND", "ROCK", "BUG", "GHOST", "STEEL", "FIRE", "WATER", "GRASS",
         "ELECTRIC", "PSYCHIC", "ICE", "DRAGON", "DARK", "FAIRY")
TIMES = {0: "morning", 1: "midday", 2: "evening", 3: "night", 4: "daylight"}
# The 18 "Investigated ..." tasks: species -> the request in dev/builders/town_maps/hisui.py (hi_rq<n>_done) whose
# subject it is (the game's own lines, common/pokedex 99-119, matched to our requests' people and words)
# The game's own task lines (common/pokedex): kind -> line ("[VAR 0107 0000]" the move, "[VAR 0103 0000]" the type)
LINES = {"catch": 63, "defeat": 64, "give_food": 65, "use_move": 66, "forms": 67, "catch_large": 69, "catch_small": 70,
         "catch_heavy": 71, "catch_light": 72, "defeat_with_type": 73, "catch_alpha": 74, "evolve": 75,
         "stun_with_items": 76, "catch_unseen": 77, "scare_with_scatter_bang": 78, "lure_with_pokeshi": 79,
         "strong_style": 80, "agile_style": 81, "leap_from_trees": 87, "leap_from_leaves": 88, "leap_from_snow": 89,
         "leap_from_ore": 90, "leap_from_tussocks": 91, "catch_sleeping": 92, "catch_in_air": 93, "part_of_arceus": 98}
TIME_LINES = {"morning": 82, "midday": 83, "evening": 84, "night": 85, "daylight": 86}
# The request tasks' lines (99-119, in PKHeX's order of the file's Hash_06: lines 110 and 114 are empty)
QUEST_LINES = {268: 99, 41: 100, 399: 101, 133: 102, 47: 103, 77: 104, 425: 105, 185: 107, 122: 108, 415: 109,
               417: 111, 453: 112, 299: 113, 35: 115, 220: 116, 242: 117, 37: 118, 358: 119}
QUESTS = {35: 67, 37: 83, 41: 9, 47: 33, 77: 19, 122: 21, 133: 52, 185: 36, 220: 76, 242: 74, 268: 10, 299: 58,
          358: 85, 399: 8, 415: 57, 417: 35, 425: 7, 453: 34}


def main():
    tools = _ui._tools()
    sys.path.insert(0, tools)
    import fbs, pltext   # noqa: E402
    res = os.path.join(tools, "cache", "romfs", "bin", "appli", "pokedex", "res_table")
    table = fbs.Schemas().read(open(os.path.join(res, "pokedex_research_task_table.bin"), "rb").read(),
                               "PokedexResearchTable")["Table"]
    ranks = fbs.Schemas().read(open(os.path.join(res, "pokedex_rank_table.bin"), "rb").read(), "PokedexRankTable")["Table"]
    moves = pltext.lines("common/wazaname")
    tasks = {}
    for t in table:
        kind = KINDS[int(t["TaskType"])]
        what = None
        if kind == "use_move":
            what = key(moves[int(t["Move"])])
        elif kind == "defeat_with_type":
            what = TYPES[int(t["MoveType"])]
        elif kind == "catch_at_time":
            what = TIMES[int(t["TimeOfDay"])]
        goals = sorted(int(t["Threshold%d" % i]) for i in range(1, 6) if int(t["Threshold%d" % i]) > 0)
        if kind in ("forms", "part_of_arceus", "species_quest") and not goals:
            goals = [1]
        tasks.setdefault(str(t["Species"]), []).append([kind, what, goals, int(t["PointsSingle"]) + int(t["PointsBonus"])])
    text = pltext.lines("common/pokedex")

    def line(i):
        return (text[i].replace("\u2019", "'").replace("[VAR 0107 0000]", "{move}").replace("[VAR 0103 0000]", "{type}")
                .replace("[VAR 0101 0000]", "{name}"))
    labels = {k: line(i) for k, i in LINES.items()}
    labels.update({"time:" + k: line(i) for k, i in TIME_LINES.items()})
    labels.update({"quest:%d" % k: line(i) for k, i in QUEST_LINES.items()})
    labels["unknown"] = line(121)
    out = {"ranks": [int(r["Required"]) for r in sorted(ranks, key=lambda r: r["Rank"])],
           "tasks": {k: tasks[k] for k in sorted(tasks, key=int)},
           "quests": {str(k): v for k, v in QUESTS.items()}, "labels": labels}
    missing = [s for s in out["quests"] if not any(t[0] == "species_quest" for t in out["tasks"].get(s, []))]
    assert not missing, missing
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print("%d species, %d tasks -> %s" % (len(tasks), len(table), os.path.relpath(OUT, _ui.GAME)))


if __name__ == "__main__":
    main()
