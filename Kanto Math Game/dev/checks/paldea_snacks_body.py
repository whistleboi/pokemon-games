# Snacksworth at Blueberry's front gate and the 25 old legends his treats call (F11b, 12-12; src/world/paldea_snacks.py), each
# at its own spot in Paldea; and the menu-era Terarium and Blueberry Academy gone.
#   bash dev/checks/run.sh paldea_snacks
import collections
import datetime
import json
import os
import random
import pygame
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.states.overworld import CityState, PlayState
from src.states.battle import legend_back
from src.world import paldea_snacks as sn
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
story = g.story_manager
F = story.story_flags
F.update(paldea_version="SCARLET", received_starter_paldea=True, pd_ud_done=True, pd_ride_climb=True, pd_ceremony=True, pd_bombirdier=True)
for p in story.player_team:
    p.level = 100
    p.current_hp = p.get_max_hp()

print("1) who stands where", flush=True)
at = {}
for area, m in T.items():
    for sp in m.get("people", []):
        for c in (sp if isinstance(sp, list) else [sp]):
            lg = ((c.get("event") or {}).get("legend") or {}) if isinstance(c, dict) else {}
            if isinstance(lg, dict) and str(lg.get("victory_flag", "")).startswith("snacksworth_"):
                at.setdefault(lg["victory_flag"][12:-7], []).append((area, c))
check(sorted(at) == sorted(sn.BY_KEY) and all(len(v) == 1 for v in at.values()) and len(at) == 25, f"25 legends, each on one map ({len(at)})")
check(all((c["event"]["legend"]["id"], c["event"]["legend"]["level"], c["event"]["legend"]["tera"]) == (sn.BY_KEY[k][1], sn.BY_KEY[k][3], sn.BY_KEY[k][8])
          and c["event"]["legend"]["no_shiny"] and "world:paldea_snacks:" + k in c["condition"] for k, v in at.items() for _a, c in v),
      "its number, level and Tera Type; never Shiny; only with its treat")
sides = collections.Counter(r[4] for r in sn.LEGENDS)
check(sides == {"SV": 4, "S": 9, "V": 9, "": 3}, f"Scarlet's 13 and Violet's 13 treats, 4 in both, 3 from group quests only {dict(sides)}")

print("2) Snacksworth", flush=True)
F["pd_bbq"] = {"active": [], "done": 0}
st = town("TERARIUM_CENTRAL_PLAZA", (62, 39), room="entrance", face=(0, -1))
who = [c for sp in T["TERARIUM_CENTRAL_PLAZA"]["rooms"]["entrance"]["people"] for c in (sp if isinstance(sp, list) else [sp]) if c.get("text") == "Snacksworth"]
check(len(who) == 1 and who[0]["condition"] == ["pd_ud_done"], "inside Blueberry's front doors once the Indigo Disk's story is told")


def talk():
    said.clear()
    sn.event(st, who[0]["event"], [], lambda ls: said.extend(ls))
    settle(200)
    if g.current_state is not st:
        g.change_state(st)
    return heard()


h = talk()
check("Snacksworth" in h and "10 more Blueberry Quests" in h and not sn.treats(story), f"none yet: ten quests for a treat {said[-1:]}")
F["pd_bbq"]["done"] = 9
talk()
check(not sn.treats(story), "nine: not yet")
F["pd_bbq"]["done"] = 10
h = talk()
check(len(sn.treats(story)) == 1 and "Treat!" in h and "Look for" in h, f"ten: the {sn.treats(story)} treat, and where to look")
talk()
check(len(sn.treats(story)) == 1, "only the one")
for side, own in (("SCARLET", "S"), ("VIOLET", "V")):
    F["paldea_version"] = side
    F.pop(sn.FLAG, None)
    F["pd_bbq"]["done"] = 130
    while sn.give(story):
        pass
    mine = sn.treats(story)
    check(len(mine) == 13 and all(own in sn.BY_KEY[k][4] for k in mine), f"{side.title()}: its own 13 first")
    F["pd_bbq"]["done"] = 999
    while sn.give(story):
        pass
    check(len(sn.treats(story)) == 25 and len(set(sn.treats(story))) == 25 and sn.waiting(story) == 0, "then the other twelve, each once")
F["paldea_version"] = "SCARLET"
F.pop(sn.FLAG)
F["snacksworth_entei_caught"] = True
F["pd_bbq"]["done"] = 999
while sn.give(story):
    pass
check("entei" not in sn.treats(story) and len(sn.treats(story)) == 24, "one caught in the old menu's days: no treat for it")
F.pop("snacksworth_entei_caught")

print("3) each one is there for its treat, and battles", flush=True)
F[sn.FLAG] = list(sn.BY_KEY)
bad, places = [], []
for key, pid, nm, lv, _w, _g, _t, _where, tera, moves in sn.LEGENDS:
    area, c = at[key][0]
    F[sn.FLAG] = []
    off = not story.special_condition("world:paldea_snacks:" + key)
    F[sn.FLAG] = [key]
    off = off and story.special_condition("world:paldea_snacks:" + key)
    from src.world import walked_legend as WL
    story.current_area_key = area
    WL.event(g.current_state, c["event"], [], None)
    b = g.current_state
    b = getattr(b, "next_state", None) or b
    for _ in range(40):
        if hasattr(g.current_state, "opponent") or type(g.current_state).__name__.endswith("BattleState"):
            break
        settle(1)
    b = g.current_state
    b = getattr(b, "next_state", None) or b
    mon = getattr(b, "opponent", None) or getattr(b, "opponent_active", None) or getattr(b, "wild_pokemon", None) or (getattr(b, "opponent_team", None) or [None])[0]
    if not (off and mon and mon.id == pid and mon.level == lv and mon.tera_type == tera and not mon.is_shiny and list(mon.moves) == moves and b.victory_flag == sn.flag(key)):
        bad.append((key, off, mon and (mon.id, mon.level, mon.tera_type, list(mon.moves))))
    g.change_state(st)
check(not bad, f"all 25: gone without the treat; with it, its level, Tera Type and Scarlet's moves {bad[:3]}")
k = sn.flag("raikou")
F[sn.FLAG] = ["raikou"]
F[k] = True
F["legend_rematch_" + k] = datetime.date.today().toordinal()
check(not legend_back(F, k) and "raikou" not in sn.left(story), "beaten: gone for today")
F["legend_rematch_" + k] -= 1
check(legend_back(F, k), "back the next day")
F.pop("legend_rematch_" + k)
check(sn._caught(story, "raikou") and not legend_back(F, k), "caught: for good")
F.pop(k)
M = json.load(open("assets/audio/music/paldea/music.json", encoding="utf-8"))["legends"]
check(all(os.path.isfile("assets/audio/music/paldea/%s.ogg" % M.get(str(r[1]))) for r in sn.LEGENDS) and len({M[str(r[1])] for r in sn.LEGENDS}) == 15,
      "Scarlet's own battle music for each (15 themes)")

print("4) the menu-era Terarium and academy are gone", flush=True)
SP = g.loader.area_data["STORY_PROGRESSION"]
check("TERARIUM" not in SP and "BLUEBERRY_ACADEMY" not in SP, "no menu areas")
mv = g.loader.area_data["AREA_MOVED"]
check(mv.get("TERARIUM") == mv.get("BLUEBERRY_ACADEMY") == "TERARIUM_CENTRAL_PLAZA", "a save standing in one wakes in the Central Plaza")
dead = [(a, o.get("target_area")) for a, v in SP.items() if v.get("region") == "PALDEA" for o in (v.get("travel_options") or []) + (v.get("route_menu") or [])
        if o.get("target_area") and o["target_area"] not in SP]
check(not dead and SP["TERARIUM_CENTRAL_PLAZA"]["next_area"] in SP, f"no button leads to a place that's gone {dead[:4]}")
print(f"##### {len(fails)} failures")
