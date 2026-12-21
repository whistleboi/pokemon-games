# The Decolore Islands, D11 (12-21): the Paladin Tower's islet - on Decolore's world grid, off the Queen onto its pier, ground, reach,
# its door into the tower's lobby, and its 3D look (kanto_handoff/decolore_map_tools/tower.py; the climb itself: decolore_tower).
#   bash dev/checks/run.sh decolore_tower_isle
AREAS = ("PALADIN_TOWER_ISLE",)
CHAIN = ["PALADIN_TOWER_ISLE"]
DOCK = (30, 55)
FLAGS = ("dc_pa_done",)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
