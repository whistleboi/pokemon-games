# Emerald's Trainer Hill off Route 111 (Hoenn G6c, 12-14; src/world/trainer_hill.py, hoenn_rom_tools/h_g6_hill.py and
# dump.py --hill): walked in from Route 111's gate; the lobby (closed till the Hall of Fame), the four modes' own floors
# and Trainers from Emerald's tables, their teams at your highest level with no Exp. or money, losing back to the lobby,
# and the owner's prize by time.
#   cat dev/checks/harness_head.py dev/checks/hoenn_hill_body.py > dev/checks/out/check_hoenn_hill.py
import json
import os
from src.states.overworld import PlayState
from src.dungeon import core
from src.ui import challenge_clock as _ck
from src.world import trainer_hill as _th

fails = 0
g.dungeon_routes = True
g.walk_towns = True
MAPS = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
DATA = g.loader.area_data["STORY_PROGRESSION"]
HILL = MAPS["HOENN_TRAINER_HILL"]
POOL = DATA["HOENN_TRAINER_HILL"]["trainer_pool"]
SHOTS = os.environ.get("HILL_SHOTS")   # (a folder: the maps' pictures saved there, to look at)


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def frames(p, n=1):
    for _ in range(n):
        g.current_state.update()
        g.current_state.draw()


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(SHOTS, name + ".png"))


def settle(n=900, until=None):
    for _ in range(n):
        cs = g.current_state
        if until and until(cs):
            return cs
        if getattr(cs, "dialogue_box", None) is not None and getattr(cs.dialogue_box, "visible", False):
            cs.dialogue_box.advance()
        frames(cs)
    return g.current_state


def on_map(cs):
    return getattr(cs, "run", None) is not None and cs._ready() and not getattr(cs.dialogue_box, "visible", False)


def enter(index=0):
    story.current_area_key, story.last_area_key = "HOENN_TRAINER_HILL", "HOENN_ROUTE_111"
    core.ENTRANCE_INDEX, core.ENTRANCE_COUNT = 0, 0
    p = PlayState(g)
    g.states["play"] = p
    g.change_state(p)
    frames(p, 3)
    if index:
        p._warp(index, 2, 2)
        frames(p, 2)
    return p


def people(p):
    return {(m.payload or {}).get("text"): (m.x, m.y) for m in p.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict)}


def trainers(p):
    return {POOL[m.payload[0]]["name"]: (m.x, m.y) for m in p.run.floor.movers
            if m.kind == "trainer" and isinstance(m.payload, (list, tuple)) and isinstance(m.payload[0], int)}


def up_stairs(p, at):
    p.run.floor.movers = [m for m in p.run.floor.movers if m.kind == "figure"]
    p.run.player, p.anim = (at[0], at[1] + 1), 0
    p.step(0, -1)
    return settle(600, until=on_map)


for k in [k for k in story.story_flags if k.startswith("th_")] + ["challenge_clock", "beat_hoenn_champion"]:
    story.story_flags.pop(k, None)
story.player_team = [mk(254), mk(260)]
story.player_team[0].level, story.player_team[1].level = 60, 55
for q in story.player_team:
    q.current_hp = q.get_max_hp()

print("1) the way in, from Route 111")
r111 = MAPS["HOENN_ROUTE_111"]
_gate = [k for k, v in r111["exits"].items() if v == "HOENN_TRAINER_HILL"]
check(_gate == ["C"] and r111["art"][113][31] == "D" and r111["art"][112][31] == "C" and any(o.get("target_area") == "HOENN_TRAINER_HILL" for o in DATA["HOENN_ROUTE_111"]["route_menu"]),
      f"Route 111: Emerald's gate building (its door 31,113) leads into the Trainer Hill ({_gate})")
check(len(HILL["floors"]) == 18 and HILL.get("warp_world") == "trainer_hill" and HILL["floor_names"][0] == "Lobby"
      and HILL["floor_names"][-1] == "Rooftop",
      f"...the lobby, the four modes' 1F-4F and the roof: 18 floors ({len(HILL['floors'])}, {HILL['floor_names'][:3]}...)")
story.current_area_key, story.last_area_key = "HOENN_ROUTE_111", "MAUVILLE_CITY"
_r = PlayState(g); g.states["play"] = _r; g.change_state(_r); frames(_r, 3)
_r.run.floor.movers = [m for m in _r.run.floor.movers if m.kind == "figure"]
_r.run.player, _r.anim = (31, 114), 0
_r.step(0, -1)
_in = settle(900, until=lambda cs: on_map(cs) and cs is not _r)
check(story.current_area_key == "HOENN_TRAINER_HILL" and getattr(getattr(_in, "run", None), "index", None) == 0,
      f"...walked through the gate's door: in the lobby ({story.current_area_key})")
p = enter()
shot("hill_lobby")
check(p.run.index == 0 and (p.run.floor.w, p.run.floor.h) == (19, 17), f"...in at Emerald's lobby, 19 x 17 ({p.run.index}, {p.run.floor.w}x{p.run.floor.h})")
_lob = people(p)
check(_lob.get("Receptionist") == (11, 6) and _lob.get("Nurse") == (4, 9) and _lob.get("Clerk") == (14, 9),
      f"...the receptionist, the nurse and the clerk where Emerald has them ({_lob})")

print("2) before the Hall of Fame")
_said = []
_th.event(p, {"th": "desk"}, [], lambda l: _said.extend(l))
check(any("getting things ready" in s for s in _said), f"...the receptionist: still getting things ready ({_said[-1:]})")
p = up_stairs(p, (9, 1))
check(p.run.index == 0, f"...and the stairs up wait ({p.run.index})")
_mart = []
from src.states.systems.mart import PokeMartState as _PMS
_th._mart(p, lambda l: None)
_m = settle(200, until=lambda cs: isinstance(cs, _PMS))
_stock = list(getattr(_m, "stock", None) or getattr(_m, "items", None) or [])
check(isinstance(_m, _PMS) and "SUPER_POTION" in json.dumps(_stock) and "FULL_RESTORE" not in json.dumps(_stock),
      f"...the clerk's shelf: Emerald's basic one ({str(_stock)[:80]})")
g.change_state(p); frames(p, 2)

print("3) signing up")
story.story_flags["beat_hoenn_champion"] = True
_th.event(p, {"th": "desk"}, [], lambda l: None)
_pk = settle(300, until=lambda cs: type(cs).__name__ == "PickListState")
_rows = [c[0] for c in getattr(_pk, "choices", [])]
if type(_pk).__name__ == "PickListState":
    _pk.pick("NORMAL")
p = settle(600, until=on_map)
check(_rows[:4] == ["Normal", "Variety", "Unique", "Expert"] and story.story_flags.get("th_mode") == "NORMAL" and _ck.running(story),
      f"...four modes; Normal picked, the clock runs ({_rows}, {story.story_flags.get('th_mode')})")
p = up_stairs(p, (9, 1))
shot("hill_normal_1f")
_one = trainers(p)
check(p.run.index == 1 and _one.get("Hex Maniac Alaina") == (11, 6) and _one.get("Triathlete Alfonso") == (13, 7),
      f"...up to Normal 1F: Alaina and Alfonso where Emerald stands them ({p.run.index}, {_one})")
_mv = HILL["floors"][1].get("moves", {})
check(_mv.get("11,6", {}).get("d") == "d" and _mv.get("13,7", {}).get("d") == "l" and _mv.get("13,7", {}).get("s") == 2,
      f"...facing and seeing as in Emerald: Alaina down, Alfonso left 2 tiles, both watching 11,7 ({_mv})")

frames(p, 3)   # (a frame on the floor: each trainer looks the way Emerald has them)
p.run.floor.movers = [m for m in p.run.floor.movers if m.kind in ("figure", "trainer")]
p.run.player, p.anim = (11, 8), 0
p.step(0, -1)
_seen = settle(400, until=lambda cs: type(cs).__name__ == "TrainerIntroState")
_sb = getattr(_seen, "next_state", None)
check(type(_seen).__name__ == "TrainerIntroState" and getattr(_sb, "trainer_name", "") in ("Hex Maniac Alaina", "Triathlete Alfonso")
      and (getattr(_sb, "battle_options", {}) or {}).get("double"),
      f"...step onto 11,7, the tile both watch: a tag battle ({type(_seen).__name__}, {getattr(_sb, 'trainer_name', None)})")
g.change_state(p); frames(p, 2)
print("4) a Hill battle")
_i = next(i for i, t in enumerate(POOL) if t["name"] == "Hex Maniac Alaina")
p.trigger_trainer_battle(specific_index=_i)
_intro = settle(200, until=lambda cs: type(cs).__name__ == "TrainerIntroState")
b = getattr(_intro, "next_state", None)
_team = [(q.id, q.level, getattr(q, "held_item", None)) for q in getattr(b, "opponent_team", [])]
check(_team == [(200, 60, "BRIGHT_POWDER"), (338, 60, "FOCUS_BAND"), (344, 60, "SHELL_BELL")],
      f"...Alaina's three from Emerald's table (Misdreavus, Solrock, Claydol), at your highest level, holding their items ({_team})")
check(getattr(b, "opponent_team", [None])[0] is not None and list(getattr(b.opponent_team[0], "preset_moves", []) or [])[:2] == ["SHADOW-BALL", "PSYCHIC"],
      f"...with their own moves ({getattr(b.opponent_team[0], 'preset_moves', None) if b else None})")
check(b is not None and b.battle_options.get("no_xp") and b.battle_options.get("no_prize") and (b.facility or {}).get("world") == "trainer_hill",
      f"...no Exp. and no prize money; the Hill hears how it ends ({getattr(b, 'battle_options', None)}, {getattr(b, 'facility', None)})")
if b is not None:
    b.player_pokemon, b.opponent_pokemon = story.player_team[0], b.opponent_team[0]
    _xp0 = story.player_team[0].exp if hasattr(story.player_team[0], "exp") else None
    check(b._award_battle_xp() == [] and (_xp0 is None or story.player_team[0].exp == _xp0), "...a KO here gives no Exp.")
g.change_state(p); frames(p, 2)
_lose = _th.after_battle(g, {"world": "trainer_hill"}, False)
if callable(_lose):
    _lose()
p = settle(900, until=lambda cs: on_map(cs) and cs is not p)
check(not story.story_flags.get("th_on") and not _ck.running(story) and p.run.index == 0 and tuple(p.run.player) == (9, 8),
      f"...lose: the challenge is over, back before the receptionist ({p.run.index}, {p.run.player})")

print("5) every mode's floors and Trainers")
_names = []
for i in range(1, 17):
    f = HILL["floors"][i]
    _names += f.get("trainer_spots", [])
check(len(_names) == 32 and sorted(_names) == sorted(t["name"] for t in POOL) and len(POOL) == 32,
      f"...32 Trainers, two on each of the 16 floors, every one in the area's pool ({len(_names)})")
_pics = [t["sprite"] for t in POOL if not os.path.exists(os.path.join("assets", "sprites", "trainers", t["sprite"]))
         and not os.path.exists(os.path.join("assets", "graphics", "sprites", "trainers", t["sprite"]))]
_looks = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
check(not _pics and all(f"HOENN_TRAINER_HILL:{n}" in _looks for n in _names),
      f"...each with Emerald's battle picture and walking sheet ({_pics[:3]})")
_slide = sum(row.count(c) for row in HILL["floors"][8]["art"] for c in "3456")
_ice = sum(row.count("%") for row in HILL["floors"][7]["art"])
check(_slide >= 20 and _ice >= 60, f"...Variety 4F's arrow floor carries you, Variety 3F's floor is slippery ({_slide}, {_ice})")
story.story_flags["th_on"] = True; story.story_flags["th_mode"] = "VARIETY"
p.run.index = 17
check(_th.warp(p, (9, 5), (4, 12, 1))[:1] == (8,) and _th.warp(p, (15, 5), (0, 9, 6)) is None,
      "...the roof's stairs down go to your mode's 4F (Variety: floor 8), the lift to the lobby")
p.run.index = 0
check(_th.warp(p, (9, 1), (1, 2, 1))[:1] == (5,), "...and the lobby's stairs up to its 1F (Variety: floor 5)")
p2 = enter(7)
shot("hill_variety_3f")

print("6) the owner on the roof")
p = enter(17)
shot("hill_roof")
check(people(p).get("Owner") == (12, 7), f"...the owner on Emerald's spot ({people(p)})")
check(not any(f.items for f in p.run.floors if f), f"...and no loose items lying about the Hill ({[len(f.items) for f in p.run.floors if f]})")
story.story_flags["th_on"] = True; story.story_flags["th_mode"] = "NORMAL"
_ck.start(story, "TRAINER HILL")
story.story_flags["challenge_clock"]["start"] -= 11 * 60
_had = story.inventory.get("TM049", 0)
_said = []
_th.event(p, {"th": "owner"}, [], lambda l: _said.extend(l))
check(story.inventory.get("TM049", 0) == _had + 1 and story.story_flags.get("th_best_NORMAL") and not story.story_flags.get("th_on")
      and not _ck.running(story), f"...under 12 minutes: Normal's grand prize, TM049 Sunny Day; the best time kept ({_said[1:2]})")
story.story_flags["th_on"] = True; story.story_flags["th_mode"] = "NORMAL"
_ck.start(story, "TRAINER HILL")
story.story_flags["challenge_clock"]["start"] -= 25 * 60
_gb = story.inventory.get("GREAT_BALL", 0)
_said = []
_th.event(p, {"th": "owner"}, [], lambda l: _said.extend(l))
check(story.inventory.get("GREAT_BALL", 0) == _gb + 1 and any("record is" in s for s in _said),
      f"...slower: a Great Ball, and the record stands ({_said[-2:-1]})")
check([_th.prize_for("EXPERT", s * 60) for s in (11, 12.5, 13.5, 15, 17)] == ["TM058", "ETHER", "MAX_POTION", "REVIVE", "FLUFFY_TAIL"],
      "...Emerald's prizes by time: the grand prize, Ether, Max Potion, Revive, Fluffy Tail")

print(f"\n##### {fails} failures")
