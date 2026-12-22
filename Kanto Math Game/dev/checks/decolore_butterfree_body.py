# The Decolore Islands, D13 (12-21): Butterfree Isle's map - on Decolore's world grid, off the Queen onto its pier, ground, reach, the
# Berry farmer's cabin, and its 3D look (kanto_handoff/decolore_map_tools/butterfree.py; its story: decolore_butterfree_story).
#   bash dev/checks/run.sh decolore_butterfree
AREAS = ("BUTTERFREE_ISLE",)
CHAIN = ["BUTTERFREE_ISLE"]
DOCK = (35, 71)
FLAGS = ("dc_pa_done",)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
