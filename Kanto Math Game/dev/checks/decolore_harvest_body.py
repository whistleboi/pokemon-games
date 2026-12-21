# The Decolore Islands, D5b (12-21): Harvest Island, one area: ground under every tile, everyone, every ball and sign within reach
# from the dock, the rooms.
#   bash dev/checks/run.sh decolore_harvest
AREAS = ("HARVEST_ISLAND",)
CHAIN = ["HARVEST_ISLAND"]
DOCK = (43, 94)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
