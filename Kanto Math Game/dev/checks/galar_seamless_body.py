# Galar's seamless trial (12-18, Systems 2 - Jordan: "Start hisui galar. It is the vision so push forward with it"): the Wild
# Area's pieces, the routes and the towns' edges walk as one, with no screen between them; the towns' buildings keep their
# doors, the mines and tunnels their mouths; the Isle of Armor and the Crown Tundra are each a world of their own.
# Options > Gameplay > "Seamless world". src/world/seamless.py; walk heights baked by dev/tools/seamless_ground_bake.py.
#   bash dev/checks/run.sh galar_seamless
import json
import os

exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
g.dungeon_routes = True
g.walk_towns = True
g.live3d_headless = True
story.starting_region = "GALAR"
story.story_flags["galar_version"] = "SHIELD"
story.autosave = False
story.current_area_key = "GALAR_ROUTE_1"   # (the region is read from where you are)
story.prefs.pop("seamless_world", None)

print("the world file:")
W = json.load(open("assets/3d/galar/_world.json", encoding="utf-8"))
check(len(W) >= 40 and {v["world"] for v in W.values()} == {"galar", "armor", "crown"},
      "%d outdoor scenes placed: the mainland, the Isle of Armor, the Crown Tundra" % len(W))
check(seamless.crossing(g, "GALAR_ROUTE_1", "WEDGEHURST") is False, "switched off, a crossing is the old one")
story.prefs["seamless_world"] = True
story.badges["GALAR"] = ["GRASS", "WATER", "FIRE"]   # (the Wild Area's north half: open with three badges)
check(seamless.on(g) and seamless.open_world(g, "WEDGEHURST") and seamless.open_world(g, "WILD_AREA_NORTH")
      and not seamless.open_world(g, "GALAR_MINE") and not seamless.open_world(g, "GALAR_ROUTE_9_TUNNEL"),
      "on: routes, towns' edges and the Wild Area join; the mines and the tunnel keep their mouths")
check("WILD_AREA_NORTH" in seamless.ways(g, "WILD_AREA") and "GALAR_MINE" not in seamless.ways(g, "GALAR_ROUTE_3"),
      "the Wild Area's two halves meet; Route 3 meets the mine by its mouth")
gb = os.listdir("assets/3d/galar/_ground") if os.path.isdir("assets/3d/galar/_ground") else []
check(len(gb) >= 20, "%d routes' walk heights baked ahead" % len(gb))

OUT = os.environ.get("SEAM_SHOTS")
print("Route 1 into Wedgehurst and back out:")
try:
    enter("GALAR_ROUTE_1", "POSTWICK")
    t1 = cross("GALAR_ROUTE_1", "WEDGEHURST", OUT and OUT + "/galar_1_%s.png")
    check(t1 is not None and t1 < 3.0, "arrival in town under 3 s")
    t2 = cross("WEDGEHURST", "GALAR_ROUTE_1", OUT and OUT + "/galar_2_%s.png")
    check(t2 is not None and t2 < 3.0, "out of the town onto the route: arrival under 3 s")
except Exception as e:
    import traceback
    traceback.print_exc()
    check(False, "walking Route 1 -> Wedgehurst -> Route 1: %s %s" % (type(e).__name__, e))
print("the Wild Area:")
try:
    enter("WILD_AREA", "MOTOSTOKE")
    t3 = cross("WILD_AREA", "WILD_AREA_NORTH", OUT and OUT + "/galar_3_%s.png")
    check(t3 is not None and t3 < 3.0, "arrival under 3 s")
except Exception as e:
    import traceback
    traceback.print_exc()
    check(False, "walking the Wild Area: %s %s" % (type(e).__name__, e))
story.prefs.pop("seamless_world", None)
print("##### %d failures" % len(fails))
