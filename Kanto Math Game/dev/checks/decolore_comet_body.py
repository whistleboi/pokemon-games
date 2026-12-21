# The Decolore Islands, D7 (12-21): the comet island on its night: ground under every tile, everyone, every ball and sign within reach.
#   bash dev/checks/run.sh decolore_comet
AREAS = ("COMET_ISLAND",)
CHAIN = ["COMET_ISLAND"]
DOCK = (42, 106)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
check(seamless.scene_name(g, "COMET_ISLAND") == "COMET_ISLAND", "the island as it stands now")
print("##### %d failures" % len(fails))
