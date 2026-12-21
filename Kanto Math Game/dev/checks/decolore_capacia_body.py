# The Decolore Islands, D5b (12-21): Capacia Island, three areas from port to port: walked over both seams, ground under every tile,
# everyone, every ball and sign within reach from the dock, the rooms - and the heights both ways: dry before the wish, green after.
#   bash dev/checks/run.sh decolore_capacia
AREAS = ("CAPACIA_ISLAND", "CAPACIA_HEIGHTS", "CAPACIA_PORT")
CHAIN = ["CAPACIA_ISLAND", "CAPACIA_HEIGHTS", "CAPACIA_PORT"]
DOCK = (46, 53)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("the heights before and after the wish:")
from src.states.overworld import walk_town as _wt
H = json.load(open("assets/data/town_maps.json", encoding="utf-8"))["CAPACIA_HEIGHTS"]
dry = H["story_maps"][0]["map"]
for f in ("dc_ca_wish",):
    story.story_flags.pop(f, None)
check(seamless.scene_name(g, "CAPACIA_HEIGHTS") == "CAPACIA_HEIGHTS" and not any("~" in r for r in dry["art"]), "dry: brown hills, and no water in the lake")
story.story_flags["dc_ca_wish"] = True
check(seamless.scene_name(g, "CAPACIA_HEIGHTS") == "CAPACIA_HEIGHTS_GREEN" and sum(r.count("~") for r in H["art"]) > 100, "after the wish: green hills and a lake")
check(all(a == b or {a, b} == {"~", "c"} for r, q in zip(dry["art"], H["art"]) for a, b in zip(r, q)), "and nothing else has moved")
W = json.load(open("assets/3d/decolore/_world.json", encoding="utf-8"))
check(W["CAPACIA_HEIGHTS"] == W["CAPACIA_HEIGHTS_GREEN"], "the same spot of the world")
print("##### %d failures" % len(fails))
