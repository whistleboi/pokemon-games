# Kalos canon gap G6 (12-14, ROADMAP_KALOS "Canon gaps", Tip C): X's items off our old grid, walked as X walks them -
# its ledges (tag-oriented, kalos_ledges.json), grind rails on Routes 13 / 18, stepping pillars ("hops"), Cyllage's bike
# slope, Terminus Cave's rope bridge; X's field obstacles on the grid (rocks, cracked walls, Cut trees, waterfalls,
# Route 22's Strength boulders and hollows); Adelbert; Route 15's Berry tree. CANON.md's agreed differences: none left.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g6
import json
import os

import pygame

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "kalos_version": "X", "move_offer_kalos": True, "beat_kalos_champion": True})
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
SHOTS = os.environ.get("G6_SHOTS")   # (a folder: screenshots of the new pieces, for a look)


def part(area, room=None):
    m = _tm[area]
    return m["rooms"][room] if room else m


def at(area, xy, room=None):
    return part(area, room)["art"][xy[1]][xy[0]]


def gives(area, item, room=None):
    """An option on the map that gives this item (a ball), or a hidden item of it."""
    m = part(area, room)
    if item in (m.get("hidden") or {}).values():
        return True
    for w in m.get("people") or []:
        for o in (w if isinstance(w, list) else [w]):
            if isinstance(o, dict) and item in ((o.get("event") or {}).get("gift_item") or {}):
                return True
    return False


def here():
    st = g.current_state
    return tuple(st.run.player) if getattr(st, "run", None) is not None else tuple(st.player)


def ride_done(n=40):
    for _ in range(n):
        settle(30)
        if not getattr(g.current_state, "_scene_lock", False):
            break


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(pygame.display.get_surface(), os.path.join(SHOTS, name + ".png"))


def give(*items):
    for i in items:
        story.inventory[i] = 1


def take(*items):
    for i in items:
        story.inventory.pop(i, None)


print("1) the 17 items once left out are on the maps")
for area, room, item in (("CYLLAGE_CITY", None, "X_DEFENSE"), ("CYLLAGE_CITY", None, "X_SP_ATK"), ("SNOWBELLE_CITY", None, "FULL_RESTORE"),
                         ("KALOS_ROUTE_8", None, "HP_UP"), ("KALOS_ROUTE_13", None, "SMOOTH_ROCK"), ("KALOS_ROUTE_13", None, "SUN_STONE"),
                         ("KALOS_ROUTE_13", None, "FLAME_PLATE"), ("KALOS_ROUTE_18", None, "PP_UP"), ("KALOS_ROUTE_19", None, "MAX_REVIVE"),
                         ("TERMINUS_CAVE", "1f", "STAR_PIECE"), ("VICTORY_ROAD_KALOS", "c5", "DRAGON_FANG"), ("KALOS_ROUTE_8", None, "ESCAPE_ROPE"),
                         ("KALOS_ROUTE_15", None, "X_DEFENSE"), ("KALOS_ROUTE_16", None, "MAX_REVIVE"), ("FROST_CAVERN", None, "ESCAPE_ROPE"),
                         ("KALOS_ROUTE_22", None, "MAX_ELIXIR"), ("VICTORY_ROAD_KALOS", "c5", "ESCAPE_ROPE"), ("KALOS_ROUTE_22", None, "TM149")):
    check(gives(area, item, room), f"{area}{'/' + room if room else ''}: {item}")   # (TM149: Earthquake, ours)
import importlib.util as _iu   # (the builder's own lists: nothing left out any more)
_sp = _iu.spec_from_file_location("kx", "dev/builders/town_maps/kalos.py")
KX = _iu.module_from_spec(_sp)
import sys as _sys
_sys.path.insert(0, "dev/builders")
_sp.loader.exec_module(KX)
check(KX.NO_HIDDEN == set() and KX.NO_BALL <= {(334, 7)}, f"kalos.py leaves nothing out but Connecting Cave's TM40 ({sorted(KX.NO_BALL)})")

print("2) X's ledges and its ways back")
r13 = part("KALOS_ROUTE_13")
check(sum(r.count(c) for r in r13["art"] for c in "_()") >= 15, "Route 13: X's ledges on the grid")
check(sum(r.count(c) for r in part("VICTORY_ROAD_KALOS", "c5")["art"] for c in "_()") >= 30, "Victory Road cave 5: its ledges walked")
check(all(at("TERMINUS_CAVE", (x, 27), "1f") == "." for x in range(37, 45)), "Terminus Cave: the rope bridge to the Star Piece")

print("3) grind rails (Roller Skates), the bike slope, the pillars")
r18 = [s for s in part("KALOS_ROUTE_18").get("scenes") or [] if s.get("condition") == ["world:kalos_story:item:ROLLER_SKATES"]]
check(len(r18) == 1 and r18[0]["cast"][0]["you"][-1] == [37, 7], "Route 18: the rail by the Wacan tree, to the PP Up's ledge")
r13r = [s for s in r13.get("scenes") or [] if s.get("condition") == ["world:kalos_story:item:ROLLER_SKATES"]]
check(len(r13r) >= 10, f"Route 13: X's ten rails ridden both ways ({len(r13r)})")
check(any(s["trigger"]["zone"][:2] == [58, 76] and s["cast"][0]["you"][-1] == [46, 81] for s in r13r),
      "Route 13: round the ravine, over the notch, down into it (the Sun Stone)")
give("ROLLER_SKATES")
st = walked("KALOS_ROUTE_18", (24, 7))
go(1, 0)
ride_done()
check(here() == (37, 7), f"Route 18: on skates onto the rail's end, carried along it ({here()})")
shot("r18_rail")
take("ROLLER_SKATES")
cyl = [s for s in part("CYLLAGE_CITY").get("scenes") or [] if s.get("condition") == ["world:kalos_story:item:BICYCLE"]]
check(len(cyl) == 8 and {tuple(s["cast"][0]["you"][-1]) for s in cyl} >= {(76, 12), (65, 15)}, "Cyllage: the bike path's two drops ridden down, west")
hops = set(part("KALOS_ROUTE_19").get("hops") or [])
check(len(hops) >= 20 and "52,41" not in hops, f"Route 19: X's pillar field as hops ({len(hops)})")
st = walked("KALOS_ROUTE_19", (48, 31))
go(0, 1, 3)
check(here()[1] >= 33 and here() in {tuple(map(int, h.split(","))) for h in hops}, f"Route 19: hopped onto the pillars, over the gaps ({here()})")
shot("r19_pillars")

print("4) X's obstacles: rocks, cracked walls, Cut trees, waterfalls")
check(sum(r.count("0") for r in part("KALOS_ROUTE_15")["art"]) == 3, "Route 15: X's three cracked walls (the Protein, the Macho Brace)")
check(sum(r.count("0") for r in part("LOST_HOTEL")["art"]) == 7, "the Lost Hotel: its seven cracked walls")
check(part("AZURE_BAY").get("smash_wild") and sum(r.count("0") for r in part("AZURE_BAY")["art"]) == 5, "Azure Bay: five rocks, broken one by one")
check(sum(r.count("2") for r in part("KALOS_ROUTE_16")["art"]) == 3, "Route 16: X's three Cut trees")
check(all(at("KALOS_ROUTE_22", (x, 44)) == "$" for x in (46, 47, 48)), "Route 22: the river's waterfall")
check(all(at("VICTORY_ROAD_KALOS", (x, 29 - 0), "c6") == "$" for x in range(13, 18)) if "c6" in _tm["VICTORY_ROAD_KALOS"]["rooms"] else True,
      "Victory Road: its waterfall")
take("HM_ROCK_SMASH", "HM_WATERFALL", "HM_CUT")
rock = next((x, y) for y, r in enumerate(part("AZURE_BAY")["art"]) for x, c in enumerate(r) if c == "0")
below = next(((rock[0] + dx, rock[1] + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
              if at("AZURE_BAY", (rock[0] + dx, rock[1] + dy)) in '."'), None)
st = walked("AZURE_BAY", below)
d = (rock[0] - below[0], rock[1] - below[1])
go(*d)
check(here() == below, f"a rock stops you without Rock Smash ({here()})")
give("HM_ROCK_SMASH")
st = walked("AZURE_BAY", below)
go(*d)
go(*d)
check(type(g.current_state).__name__ != "PlayState" or here() == rock, f"with Rock Smash it breaks ({here()})")
st = walked("KALOS_ROUTE_22", (45, 45))
check(not st.run.floor.walkable(47, 44), "the waterfall can't be climbed without Waterfall")
give("HM_WATERFALL", "HM_SURF")
st = walked("KALOS_ROUTE_22", (45, 45))
check(st.run.floor.walkable(47, 44) or (47, 44) in getattr(st.run.floor, "surf", ()) or str(st.run.floor.decor.get((47, 44), "")) != "falls:47,44",
      "with Waterfall it can")
take("HM_WATERFALL", "HM_SURF")

print("5) Route 22: Adelbert, the Strength boulders and hollows, TM26 and the Max Elixir")
r22 = part("KALOS_ROUTE_22")
check("Ace Trainer Adelbert" in r22.get("trainer_spots", []), "Ace Trainer Adelbert past the waterfall")
bars = r22.get("barred") or []
check(sum(1 for b in bars if b.get("look") == "ow:pt:rock") == 3 and sum(1 for b in bars if b.get("look") == "unseen") >= 3,
      "three boulders, three hollows")
take("HM_STRENGTH")
st = walked("KALOS_ROUTE_22", (73, 68))
go(-1, 0)
check(not flags.get("xy_r22_boulder_2"), "the boulder won't move without Strength")
give("HM_STRENGTH")
st = walked("KALOS_ROUTE_22", (73, 68))
go(-1, 0)
check(flags.get("xy_r22_boulder_2"), "with Strength it rolls into its hollow (the one to TM26)")
shot("r22_boulder")
st = walked("KALOS_ROUTE_22", (68, 66))
go(0, -1, 3)
check(here() == (68, 63), f"over the filled hollow to TM26's ledge ({here()})")
flags["xy_r22_boulder_1"] = True
take("MAX_ELIXIR")
st = walked("KALOS_ROUTE_22", (67, 71))
go(-1, 0)
check(story.inventory.get("MAX_ELIXIR", 0) > 0, "the Max Elixir in the bush beside the south-east hollow")

print("6) Route 15's Berry tree (a Leppa Berry, again after 7 days)")
take("LEPPA_BERRY")
st = walked("KALOS_ROUTE_15", (43, 6))
go(0, -1); settle(80)
check(story.inventory.get("LEPPA_BERRY", 0) == 1, f"a Leppa Berry at the foot of X's tree ({said[-2:]})")
said.clear()
go(0, -1); settle(80)
check(story.inventory.get("LEPPA_BERRY", 0) == 1 and "no Berries" in heard(), "none again till the week turns")
shot("r15_berry")

print("7) hidden items found from beside X's spot (the four on raised ground)")
take("ESCAPE_ROPE")
st = walked("KALOS_ROUTE_8", (46, 65))
go(0, -1); settle(80)
check(story.inventory.get("ESCAPE_ROPE", 0) > 0, "Route 8: the Escape Rope on the cliff arm, from the beach below")

print(f"##### {len(fails)} failures")
