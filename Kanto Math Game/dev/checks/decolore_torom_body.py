# The Decolore Islands, D4 (12-21): Torom Island and Torom Peak, cut from one island: walked up and down its ramps with no screen
# between them, every edge tile onto the next one, ground under every tile, everyone, every ball and sign within reach, the rooms.
#   bash dev/checks/run.sh decolore_torom
AREAS = ("TOROM_ISLAND", "TOROM_PEAK")
CHAIN = ["TOROM_ISLAND", "TOROM_PEAK", "TOROM_ISLAND"]
DOCK = (46, 49)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
