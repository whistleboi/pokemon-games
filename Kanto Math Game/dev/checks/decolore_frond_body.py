# The Decolore Islands, D6 (12-21): Frond Island: ground under every tile, everyone, every ball and sign within reach, the rooms.
#   bash dev/checks/run.sh decolore_frond
AREAS = ("FROND_ISLAND",)
CHAIN = ["FROND_ISLAND"]
DOCK = (38, 77)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
