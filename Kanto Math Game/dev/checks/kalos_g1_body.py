# Kalos canon gaps G1 (12-14, Jordan's picks - ROADMAP_KALOS "Canon gaps"): the Poke Radar from Sycamore Lab 2F's Inventor
# after the League, and Coumarine Hotel's Game Director - the Oval Charm for the Kalos Pokedex, the Shiny Charm for the
# National Pokedex to #721 (story condition "dex_caught:NATIONAL:721"). The rest of G1 is in its own batch's suites:
# the rides and the shuttle and the factory's third belt (kalos_b15ride), the Full Course (kalos_b14f), Santalune's ball
# and stone (kalos_exclusives). Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g1
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import feats

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "kalos_version": "X", "xy_lab_done": True, "move_offer_kalos": True,
              "kalos_power_plant_cleared": True})
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT"]
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
inv = story.inventory


def spot(area, room, text):
    m = _tm[area]["rooms"][room]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text") == text for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def visit(area, room, text):
    at = spot(area, room, text)
    if at is None:
        check(False, f"{text} stands in {area} {room}")
        return
    said.clear()
    st = town(area, at, room=room)
    talk(st, text)
    settle(300)


print("1) the Poke Radar (Sycamore Lab 2F)")
inv.pop("POKE_RADAR", None)
visit("LUMIOSE_CITY", "lab_2f", "Inventor")
check(not inv.get("POKE_RADAR") and "patient" in heard(), f"before the League: the Inventor is still at work ({heard()[:60]})")
flags["beat_kalos_champion"] = True
visit("LUMIOSE_CITY", "lab_2f", "Inventor")
check(inv.get("POKE_RADAR", 0) == 1 and flags.get("xy_poke_radar"), f"after the League: the Poke Radar ({heard()[:60]})")
visit("LUMIOSE_CITY", "lab_2f", "Inventor")
check(inv.get("POKE_RADAR", 0) == 1, "only one")

print("2) the Game Director (Coumarine Hotel 2F)")
for k in ("OVAL_CHARM", "SHINY_CHARM"):
    inv.pop(k, None)
visit("COUMARINE_CITY", "hotel_2f", "Game Director")
check(not inv.get("OVAL_CHARM") and not inv.get("SHINY_CHARM") and "Fill in your Pokedex" in heard(), f"no Pokedex done: he only asks ({heard()[:60]})")
_ci, _oi = feats.caught_in, feats._owned_ids
_kalos = feats._dex_ids(story, "KALOS")
check(len(_kalos) > 400, f"the Kalos Pokedex is Kalos's three ({len(_kalos)})")
feats.caught_in = lambda s, r: set(_kalos) if r == "KALOS" else set()
visit("COUMARINE_CITY", "hotel_2f", "Game Director")
check(inv.get("OVAL_CHARM", 0) == 1 and not inv.get("SHINY_CHARM"), f"the Kalos Pokedex caught: the Oval Charm ({heard()[:60]})")
feats._owned_ids = lambda s: set(range(1, 649))
visit("COUMARINE_CITY", "hotel_2f", "Game Director")
check(not inv.get("SHINY_CHARM"), "the National Pokedex only to #649: no Shiny Charm yet")
feats._owned_ids = lambda s: set(range(1, 719))
visit("COUMARINE_CITY", "hotel_2f", "Game Director")
check(inv.get("SHINY_CHARM", 0) == 1, f"the National Pokedex to #718 (Diancie, Hoopa, Volcanion aside): the Shiny Charm ({heard()[:60]})")
visit("COUMARINE_CITY", "hotel_2f", "Game Director")
check(inv.get("OVAL_CHARM") == 1 and inv.get("SHINY_CHARM") == 1, "one of each")
feats.caught_in, feats._owned_ids = _ci, _oi
print(f"##### {len(fails)} failures")
