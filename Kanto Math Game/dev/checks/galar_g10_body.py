# Galar canon gaps, G10 (12-15, ROADMAP_GALAR "Canon gaps"): Poke Jobs, offline - the Rotomi in every Center, today's
# board (Bulbapedia's 157 jobs, their unlocks), sending PC Pokemon for a length, their return with Exp. / effort points
# and the tier's reward, cancelling. Lean: a fresh Shield game, no save.
#   bash dev/checks/run.sh galar_g10
import json
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_jobs as gj
from src.pokemon.data import Pokemon
from src.pokemon import items as itemlib

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
story.story_flags.update({"starter_galar": 810, "galar_version": "SHIELD"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
clock = [1_800_000_000.0]
gj.NOW = lambda: clock[0]


def mon(pid, lv=20):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=3.125)
    p.level = lv
    return p


def people(m):
    ns = sorted((y, x) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N")
    return [((x, y), c) for (y, x), o in zip(ns, m.get("people", [])) for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


print("1) the jobs and the Rotomi")
J = gj.jobs(g)
check(len(J) == 157 and J[1]["company"] == "LASS" and J[157]["tier"] == 10 and J[13]["after"] == 4
      and J[15]["badges"] == 1 and J[78]["type"] is None, f"Bulbapedia's 157 jobs, their tiers and unlocks ({len(J)})")
_rooms = [(t, r) for t, m in _tm.items() if t.isupper() and isinstance(m, dict) for r, rm in (m.get("rooms") or {}).items()
          if any(c.get("text") == "Rotomi" and (c.get("event") or {}).get("world") == "galar_jobs" for _, c in people(rm))]
check(len(_rooms) == 14, f"a Rotomi in all 14 Galar Pokemon Centers ({len(_rooms)})")
_items = {k for t in gj.REWARDS.values() for r in t for x in r if isinstance(x, dict) for k in x}
check(all(itemlib.describe(k) or itemlib.describe_extra(g, k) for k in _items), "every reward item exists")

print("2) the board")
b0 = gj.board(story, g)
check(0 < len(b0) <= 8 and all(J[n]["badges"] == 0 and not J[n]["after"] for n in b0),
      f"no badges: up to eight of the starting jobs ({b0})")
check(gj.board(story, g) == b0, "the same board all day")
clock[0] += 86400
check(gj.board(story, g) != b0 or len([n for n in J if gj.is_open(story, n, g)]) <= 8, "a new board the next day")
story.badges["GALAR"] = ["GRASS", "WATER", "FIRE", "FIGHTING"]
b4 = gj.board(story, g)
check(all(n in b4 for n in gj.SEMINARS) and not any(J[n]["tier"] <= 2 for n in b4),
      f"four badges: the seminars always there, tiers I-II no longer posted ({[J[n]['tier'] for n in b4]})")
check(not gj.is_open(story, 13, g), "job 13 waits on a great job at job 4")

print("3) a job")
pc0 = sum(1 for p in story.pc_pokemon if p)
for pid in (7, 54, 60, 129, 16):
    story.deposit_to_pc(mon(pid, 20))
idx = [i for i, p in enumerate(story.pc_pokemon) if p and p.id in (7, 54, 60, 129)]
check(not gj.send(story, 46, 4, idx[:2] * 4, g), "never more than the tier's most (IV: 6)")
check(gj.send(story, 46, 4, idx, g) and all(story.pc_pokemon[i] is None for i in idx),
      "four Water types sent for 4 hours: gone from the PC")
check(not gj.send(story, 47, 4, [i for i, p in enumerate(story.pc_pokemon) if p][:1], g), "one job at a time")
check(not gj.done(story), "not back before the time's up")
clock[0] += 4 * 3600
_b = dict(story.inventory); _m = getattr(story, "money", 0)
lines = gj.finish(g, rng=random.Random(1))
back = [p for p in story.pc_pokemon if p and p.id in (7, 54, 60, 129)]
check(len(back) == 4 and sum(1 for p in story.pc_pokemon if p) == pc0 + 5, f"all four back in the PC ({len(back)})")
check(all(p.level > 20 or p.xp > 0 for p in back), f"they gained Exp. ({[(p.level, p.xp) for p in back]})")
_got = getattr(story, "money", 0) > _m or any(story.inventory.get(k, 0) > _b.get(k, 0) for k in story.inventory)
check(_got and lines[0].split(" from")[0] in gj.RESULTS, f"a result and the tier's reward ({lines})")
check(gj.result(g, 46, [mon(7)] * 6) == 2, "the most sent, all the wanted type: always a great job")

print("4) the seminar and cancelling")
i = next(i for i, p in enumerate(story.pc_pokemon) if p and p.id == 16)
gj.send(story, 83, 2, [i], g)
clock[0] += 2 * 3600 + 5
gj.finish(g)
p = next(p for p in story.pc_pokemon if p and p.id == 16)
check(int((p.__dict__.get("evs") or {}).get("SPEED", 0)) == 8 and p.level == 20, "the Speed seminar: 8 effort points, no Exp.")
gj.send(story, 46, 8, [story.pc_pokemon.index(p)], g)
_xp = p.xp
lines = gj.finish(g, cancel=True)
p = next((q for q in story.pc_pokemon if q and q.id == 16), None)
check(p is not None and p.level == 20 and p.xp == _xp and 46 in gj.state(story)["gone"].get(gj.today(), [])
      and 46 not in gj.board(story, g),
      "cancelled: straight back, nothing gained, the job gone for today")

print("5) the Rotomi")
st = town("MOTOSTOKE", (6, 7), room="center")
said.clear()
talk(st, "Rotomi")
settle(10)
cur = g.current_state
check(type(cur).__name__ == "PickListState" and cur.title == "POKE JOBS", f"the Rotomi shows today's board ({type(cur).__name__})")
cur.pick(cur.choices[0][1]); cur = until(["PickListState"])
check(getattr(cur, "title", "") == "HOW LONG?", "a job: how long")
cur.pick(1); cur = until(["PickListState"])
check(getattr(cur, "title", "").startswith("SEND 0/"), f"then which Pokemon ({getattr(cur, 'title', '')})")
cur.pick(cur.choices[0][1]); until(["PickListState"]).pick("send"); settle(5)
check(gj.state(story)["out"] and gj.state(story)["out"]["hours"] == 1, "sent from the Rotomi")

print(f"##### {len(fails)} failures")
