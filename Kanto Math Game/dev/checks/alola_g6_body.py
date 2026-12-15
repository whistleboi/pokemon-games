# Alola gap G6 (12-14, Tip C): Stoutland Search, as Ultra Sun / Ultra Moon's Ride Pager - once Mallow registers it
# (al_ride_stoutland), the MENU's STOUTLAND puts you on Stoutland (its fan-made Ride Pager sheet, rides/stoutland.png)
# and its nose shows the way to hidden items (src/world/itemfinder.py's panel). Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g6
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
flags = story.story_flags
from src.world import rides, itemfinder
from src.states.systems import home_menu

_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_pd = [c for o in _tm["PANIOLA_RANCH"]["people"] for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "al_ride_stoutland"] if "PANIOLA_RANCH" in _tm else []
check(os.path.exists("assets/graphics/dungeon/rides/stoutland.png") and "stoutland" in rides.SEATS,
      "Stoutland's ride sheet and seat are there")

print("1) The MENU's STOUTLAND")
flags.pop("al_ride_stoutland", None); flags.pop(rides.STOUTLAND_ON, None)
st = walked("ALOLA_ROUTE_2", (10, 10)) if "ALOLA_ROUTE_2" in _tm else town("HAUOLI_CITY", (19, 28))
st = g.current_state


def entries():
    return [t for t, _c, _b in home_menu.entries_for(st)]


check("STOUTLAND" not in entries(), "not before Mallow registers it")
flags["al_ride_stoutland"] = True
check("STOUTLAND" in entries(), "once registered it's on the MENU")
cb = next(c for t, c, _b in home_menu.entries_for(st) if t == "STOUTLAND")
cb(); settle(5)
check(flags.get(rides.STOUTLAND_ON) and rides.stoutland_on(story), "picked: Stoutland Search is on")
check(rides.active(st) == "stoutland", f"you ride Stoutland ({rides.active(st)})")
check(itemfinder.dowsing_on(story), "its nose: the panel that points to hidden items")
check(itemfinder.dowse(story, {"12,10": "POTION"}, (10, 10), lambda x, y: "never_found_%d_%d" % (x, y)) == (2, 0),
      "it points at a hidden item two steps east")
pic = rides.picture(g, "stoutland", "down")
check(pic is not None, "you're drawn on its back")
try:
    pygame.image.save(g.screen, "dev/checks/out/alola_g6_stoutland.png")
except Exception:
    pass
cb = next(c for t, c, _b in home_menu.entries_for(st) if t == "STOUTLAND")
cb(); settle(5)
check(not rides.stoutland_on(story) and rides.active(st) != "stoutland" and not itemfinder.dowsing_on(story),
      "picked again: off Stoutland, no panel")
flags[rides.STOUTLAND_ON] = True
story.current_area_key = "PALLET_TOWN"
check(not rides.stoutland_on(story), "outside Alola it stays home")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
