# The Decolore Islands, D1 (12-20): Honey Island, Route 24 and Honey Meadow - one piece of land cut into three areas (kanto_handoff/
# decolore_map_tools), walked with no screen between them over their own edges, by land and by sea; every room, person, ball and
# sign where it can be reached. The story is decolore_honey_story.
#   bash dev/checks/run.sh decolore_honey    (SEAM_SHOTS=<folder>: pictures of the seams and the places)
AREAS = ("HONEY_ISLAND", "UNOVA_ROUTE_24", "HONEY_MEADOW")
CHAIN = ["HONEY_ISLAND", "UNOVA_ROUTE_24", "HONEY_MEADOW", "HONEY_ISLAND"]
DOCK = (30, 48)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
