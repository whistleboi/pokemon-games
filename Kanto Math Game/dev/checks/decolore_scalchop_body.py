# The Decolore Islands, D3 (12-20): Scalchop Island and Scalchop Coast, one shell-shaped island cut into two areas, walked with no
# screen between them; every room, person, ball and sign within reach. Its festival's story is decolore_scalchop_story.
#   bash dev/checks/run.sh decolore_scalchop
AREAS = ("SCALCHOP_ISLAND", "SCALCHOP_COAST")
CHAIN = ["SCALCHOP_ISLAND", "SCALCHOP_COAST", "SCALCHOP_ISLAND"]
DOCK = (41, 48)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
