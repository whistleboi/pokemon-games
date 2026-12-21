# The Decolore Islands, D6 (12-21): Cave Island, the truck gone: ground under every tile, everyone, every ball and sign within reach, the rooms.
#   bash dev/checks/run.sh decolore_cave
AREAS = ("CAVE_ISLAND",)
CHAIN = ["CAVE_ISLAND"]
DOCK = (44, 95)
FLAGS = ("dc_cv_open",)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
