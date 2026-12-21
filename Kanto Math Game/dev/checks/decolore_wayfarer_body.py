# The Decolore Islands, D5a (12-21): Wayfarer Island, one area: ground under every tile, everyone, every ball and sign within reach
# from the dock, the rooms.
#   bash dev/checks/run.sh decolore_wayfarer
AREAS = ("WAYFARER_ISLAND",)
CHAIN = ["WAYFARER_ISLAND"]
DOCK = (40, 93)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
