# Hisui's seamless trial (12-18, Systems 2 - Jordan: "Start hisui galar. It is the vision so push forward with it"): each of
# the game's areas walks as one - the Obsidian Fieldlands' pieces with no screen between them - while the areas themselves
# are still reached by Jubilife and the base camps, as in Legends: Arceus. Options > Gameplay > "Seamless world".
# src/world/seamless.py; walk heights baked by dev/tools/seamless_ground_bake.py. Shared walk: seamless_walk_lib.py
#   bash dev/checks/run.sh hisui_seamless
import json
import os

exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
g.dungeon_routes = True
g.walk_towns = True
g.live3d_headless = True
story.starting_region = "HISUI"
story.autosave = False
story.current_area_key = "ASPIRATION_HILL"   # (the region is read from where you are)
story.prefs.pop("seamless_world", None)

print("the world file:")
W = json.load(open("assets/3d/hisui/_world.json", encoding="utf-8"))
check(len(W) >= 60 and all("size" in v for v in W.values()), "%d outdoor scenes placed, each with its map's size" % len(W))
check(len({v["world"] for v in W.values()}) >= 5, "a world per area: %s" % sorted({v["world"] for v in W.values()}))
A, B, C = "ASPIRATION_HILL", "HORSESHOE_PLAINS", "GRUELING_GROVE"
check(seamless.crossing(g, A, B) is False, "switched off, a crossing is the old one")
story.prefs["seamless_world"] = True
check(seamless.on(g) and seamless.open_world(g, A) and not seamless.open_world(g, "HISUI_JUBILIFE")
      and not seamless.open_world(g, "HISUI_VERITY_CAVERN"), "on: the Fieldlands' pieces join; Jubilife and the caves keep their doors")
check(all(W[seamless.scene_name(g, t)]["world"] == W[seamless.scene_name(g, A)]["world"] for t in seamless.ways(g, A)),
      "only the same area's pieces join (%s)" % sorted(seamless.ways(g, A)))
gb = [n for n in os.listdir("assets/3d/hisui/_ground")] if os.path.isdir("assets/3d/hisui/_ground") else []
check(len(gb) >= 50, "%d routes' walk heights baked ahead" % len(gb))

print("walking the Obsidian Fieldlands:")
OUT = os.environ.get("SEAM_SHOTS")
try:
    enter(A, B)
    t1 = cross(A, B, OUT and OUT + "/hisui_1_%s.png")
    check(t1 is not None and t1 < 3.0, "arrival under 3 s")
    t2 = cross(B, C, OUT and OUT + "/hisui_2_%s.png")
    check(t2 is not None and t2 < 3.0, "arrival under 3 s")
    st = g.current_state
    check(getattr(st, "run", None) is not None and st._dl_live() is not None, "the free camera's live view on arrival")
except Exception as e:
    import traceback
    traceback.print_exc()
    check(False, "walking %s -> %s -> %s: %s %s" % (A, B, C, type(e).__name__, e))
story.prefs.pop("seamless_world", None)
print("##### %d failures" % len(fails))
