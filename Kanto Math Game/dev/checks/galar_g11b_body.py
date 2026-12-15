# Galar canon gaps, G11 batch 2 (12-15, ROADMAP_GALAR "Canon gaps"): the Rotom Bike - ridden in the Wild Area / Isle /
# Tundra with Shift, its turbo (B) and recharge, the Watt Traders' three upgrades, the Isle's Bike Lady's paint jobs.
# Lean: a fresh Shield game, no save.
#   bash dev/checks/run.sh galar_g11b
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.states.overworld import dungeon as dn
from src.world import galar_bike as gb, galar_watts as gw

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
F = story.story_flags
F.update({"starter_galar": 810, "galar_version": "SHIELD"})
g.player_character = "red"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
clock = [1000.0]
gb.NOW = lambda: clock[0]
held = [False]
dn.running = lambda: held[0]

print("1) where you ride")
st = town("WILD_AREA", (158, 247))
check(not gb.here(st), "no bike yet: on foot")
story.inventory["BICYCLE"] = 1
check(gb.here(st), "the Wild Area with the Rotom Bike")
check(not gb.riding(st) and dn._run_pace(st, False) == 1, "walking without Shift")
held[0] = True
check(gb.riding(st) and dn._run_pace(st, True) == 2, "Shift: on the bike, running speed")
me = st._player_img()
check(me is not None and me.get_height() > st._sheet_frame(dn.sprite_map(g)["players"]["red"], st.facing, frame=0).get_height(),
      "drawn on the bike")
st2 = town("MOTOSTOKE", (40, 40))
check(not gb.here(st2) and dn._run_pace(st2, True) == 2, "a town: no bike (running)")

print("2) the turbo")
st = town("WILD_AREA", (158, 247))
check(gb.boost(st) and gb.boosting(st) and dn._run_pace(st, True) == 3, "B: the turbo, faster still")
check(not gb.boost(st), "not again straight away")
clock[0] += gb.TURBO + 0.1
check(not gb.boosting(st) and not gb.ready(st), "the boost ends, recharging")
clock[0] += gb.RECHARGE[0]
check(gb.ready(st) and gb.boost(st), f"recharged after {gb.RECHARGE[0]} s")

print("3) the Watt Traders' upgrades")
s = gw.stock(g, "meetup")
check(s[-1] == (gb.UPGRADE_ITEM, 1000), f"the first upgrade: 1,000 W ({s[-1]})")
gw.add(story, 9000)
for want, n in ((1000, 1), (3000, 2), (5000, 3)):
    line = gw.buy(g, gb.UPGRADE_ITEM, want)
    check(gb.level(story) == n and not story.inventory.get(gb.UPGRADE_ITEM), f"upgrade {n} for {want:,} W ({line})")
check(gw.watts(story) == 0 and gb.recharge(story) == gb.RECHARGE[3] and gb.next_price(story) is None
      and gw.stock(g, "meetup")[-1][0] != gb.UPGRADE_ITEM, "all three bought: the shortest recharge, no more for sale")
check(gw.stock(g, "honor")[-1][0] != gb.UPGRADE_ITEM, "only the Wild Area's traders tune it")

print("4) the Bike Lady")
_lady = [c for o in _tm["ISLE_OF_ARMOR"].get("people", []) for c in (o if isinstance(o, list) else [o])
         if isinstance(c, dict) and isinstance(c.get("event"), dict) and c["event"].get("world") == "galar_bike"]
check(len(_lady) == 1, "on the Fields of Honor")
F[gb.LEVEL] = 0
out = []
gb.event(st, {}, [], lambda l: out.extend(l))
check(any("water" in x for x in out) and not F.get(gb.PAINT), "no Water Mode yet: come back later")
F[gb.WATER_MODE] = True
gb.event(st, {}, ["Bike Lady: hi"], lambda l: None)
cur = until(["PickListState"])
cur.pick("black"); settle(10)
check(F.get(gb.PAINT) == "black" and gb.level(story) == 3, "Glistening Black: painted and fully tuned")
check(st._player_img() is not None, "drawn in its new paint")
gb.event(st, {}, ["Bike Lady: hi"], lambda l: None)
until(["PickListState"]).pick("plain"); settle(10)
check(not F.get(gb.PAINT) and gb.level(story) == 0, "back to the plain Water Mode")

print(f"##### {len(fails)} failures")
