# Kalos canon gap G5 (12-14, Jordan's pick - ROADMAP_KALOS "Canon gaps"): X's O-Powers - the gauge (10, one back every 4
# minutes), the menu (the O-Powers key item, from the start), levels 1-3 by use, Mr. Bonding giving them place by place,
# Hatching last (all the others + style 190). src/world/kalos_opowers.py over src/world/boosts.py. Glue after
# harness_head.py:
#   bash dev/checks/run.sh kalos_g5
import json
import types

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.data.save = lambda *a, **k: None
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_kd = json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))
from src.world import boosts, kalos_opowers as op
from src.pokemon import items as itemlib

clock = [1_000_000.0]
op._now = lambda: clock[0]
boosts._now = lambda: clock[0]

print("1) What you start with, the key item")
check((_kd["REGION_START"]["KALOS"].get("start_items") or {}).get("O_POWERS") == 1, "a Kalos hero starts with the O-Powers key item")
check(any("O_POWERS" in str(v) for v in vars(itemlib).values() if isinstance(v, dict)), "it's a key item (its own menu)")
check(op.have(story) == ["capture", "hp"], f"Capture and HP Restoring from the start ({op.have(story)})")
check(int(op.energy(story)) == 10, "a full gauge: 10")

print("2) Using one: cost, effect, the gauge refilling")
lines = op.use(story, "capture", 1)
check(boosts.value(story, "capture") == 1.5 and "Capture Power Lv. 1" in lines[0], f"Capture Lv. 1: X's 1.5x catch rate ({lines})")
check(abs(op.energy(story) - 6) < 1e-6, f"it cost 4 ({op.energy(story)})")
clock[0] += 4 * 60
check(abs(op.energy(story) - 7) < 1e-6, "4 minutes on: one circle back")
clock[0] += 3 * 60
check(boosts.value(story, "capture") is None, "3 minutes after it started, it's worn off")
clock[0] += 60 * 60
check(op.energy(story) == 10, "never past 10")
story.player_team[0].current_hp = 1
op.use(story, "hp", 1)
check(story.player_team[0].current_hp == min(story.player_team[0].get_max_hp(), 21), "HP Restoring Lv. 1: +20 HP at once")
flags["xy_opower"]["energy"] = 1.0
check("Not enough" in op.use(story, "capture", 1)[0], "too little energy: it says so")

print("3) Levels by use")
flags["xy_opower"]["energy"] = 10.0
check(op.level(story, "hp") == 1, "Lv. 1 to begin with")
flags["xy_opower"]["uses"]["hp"] = [14, 0]
lines = op.use(story, "hp", 1)
check(op.level(story, "hp") == 2 and any("Lv. 2" in ln for ln in lines), f"the 15th use opens Lv. 2 ({lines[-1]})")
flags["xy_opower"]["uses"]["hp"] = [15, 30]
check(op.level(story, "hp") == 3, "30 uses at Lv. 2 opens Lv. 3")
flags["xy_opower"]["uses"]["capture"] = [15, 30]
flags["xy_opower"]["energy"] = 10.0
op.use(story, "capture", 3)
check(boosts.value(story, "capture") == 2.5 and abs(op.energy(story) - 4) < 1e-6, "Capture Lv. 3: 2.5x, costs 6")

print("4) Mr. Bonding, place by place")
got = []
st = types.SimpleNamespace(game=g)
op.event(st, {"world": "kalos_opowers", "bonding": ["sp_atk"]}, ["hi"], got.append)
check("sp_atk" in op.have(story) and "Sp. Atk. Power" in " ".join(got[-1]), f"Camphrier's hotel: Sp. Atk. Power ({got[-1]})")
op.event(st, {"world": "kalos_opowers", "bonding": ["sp_atk"], "again": ["again"]}, [], got.append)
check(got[-1] == ["again"], "a second talk: just his line")
_bonds = json.dumps(json.load(open("assets/data/town_maps.json", encoding="utf-8")))
check('"again": ["Mr. Bonding: Hello again, friend! Here - another O-Power' not in _bonds, "no repeat line promises another O-Power")
op.event(st, {"world": "kalos_opowers", "bonding": ["hatching"]}, [], got.append)
check("hatching" not in op.have(story) and "every other" in got[-1][0], "Hatching: not before all the others")
op.give(story, [k for k in op.POWERS if k != "hatching"])
flags["xy_style"] = 189
op.event(st, {"world": "kalos_opowers", "bonding": ["hatching"]}, [], got.append)
check("hatching" not in op.have(story), "all the others but style 189: not yet")
flags["xy_style"] = 190
op.event(st, {"world": "kalos_opowers", "bonding": ["hatching"]}, [], got.append)
check("hatching" in op.have(story), "style 190: Hatching Power")
for (area, room), keys in op.BONDING.items():
    m = _tm[area] if room is None else _tm[area]["rooms"][room]
    evs = [o["event"] for w in m.get("people") or [] for o in (w if isinstance(w, list) else [w])
           if isinstance(o, dict) and o.get("text") == "Mr. Bonding"] + [s.get("event") for s in m.get("scenes") or [] if s.get("flag") == "xy_mr_bonding"]
    check(any(isinstance(e, dict) and e.get("bonding") == keys for e in evs), f"{area} {room or ''}: he gives {keys}")
lum = [o for w in _tm["LUMIOSE_NORTH_EAST"]["rooms"]["hotel"]["people"] for o in (w if isinstance(w, list) else [w])
       if isinstance(o, dict) and o.get("text") == "Mr. Bonding"]
check(lum and any("za_mode" in c for c in lum[0]["condition"]), "on the Lumiose maps: not in Z-A mode")

print("5) Encounter and Stealth cancel each other; the battle ones")
flags["xy_opower"]["energy"] = 10.0
op.use(story, "stealth", 1)
op.use(story, "encounter", 1)
check(boosts.value(story, "stealth") is None and boosts.value(story, "encounter") == 1.5, "Encounter puts out Stealth")
flags["xy_opower"]["energy"] = 10.0
lines = op.use(story, "attack", 1)
check(op.battle_ready() and "next battle" in lines[0] and op.energy(story) == 7.0, f"Attack Power: queued for the next battle, 3 energy ({lines})")
for k in ("speed", "critical"):
    flags["xy_opower"]["energy"] = 10.0
    op.use(story, k, 1)
q = boosts.pending_stages(story)
check([e["stat"] for e in q] == ["ATTACK", "SPEED", "CRIT"] and all(e["source"] == "o_power" for e in q),
      f"Attack, Speed and Critical Power wait for the next battle, in order ({q})")
class _B:   # (a battle as it opens: the queue taken, the first fired on the lead)
    pass
_b = _B()
_b._stage_q = boosts.take_stages(story)
check(not boosts.pending_stages(story) and len(_b._stage_q) == 3, "the battle takes the whole queue as it opens")
for k in ("defense", "sp_atk", "sp_def", "accuracy"):
    flags["xy_opower"]["energy"] = 10.0
    check("next battle" in op.use(story, k, 1)[0], f"{op.POWERS[k][0]}: queued")
check([e["stat"] for e in boosts.pending_stages(story)] == ["DEFENSE", "SPATK", "SPDEF", "ACCURACY"], "Defense, Sp. Atk, Sp. Def, Accuracy: as X names them")
boosts.take_stages(story)
check(len(op.menu_rows(story)) == 17, f"the menu lists all 17 ({len(op.menu_rows(story))})")
print(f"##### {len(fails)} failures")
