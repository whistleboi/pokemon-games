# The Decolore Islands, D4 (12-21): the Pirate Isles, two islands and a boardwalk in one area: ground under every tile, everyone,
# every ball and sign within reach from the dock, the rooms and the pirates' cove.
#   bash dev/checks/run.sh decolore_pirates
AREAS = ("DECOLORE_PIRATE_ISLES",)
CHAIN = ["DECOLORE_PIRATE_ISLES"]
DOCK = (23, 89)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
