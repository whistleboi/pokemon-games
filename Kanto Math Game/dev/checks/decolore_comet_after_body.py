# The Decolore Islands, D7 (12-21): the comet island once the comet has gone: ground under every tile, everyone, every ball and sign within reach.
#   bash dev/checks/run.sh decolore_comet_after
AREAS = ("COMET_ISLAND",)
CHAIN = ["COMET_ISLAND"]
DOCK = (42, 106)
FLAGS = ("dc_co_in", "dc_co_yard", "dc_co_calm", "dc_co_done")
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
check(seamless.scene_name(g, "COMET_ISLAND") == "COMET_ISLAND_AFTER", "the island as it stands now")
print("##### %d failures" % len(fails))
