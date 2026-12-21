# Kalos seamless (12-18, Systems 2 - Jordan: "Yes all"): Pokemon X's towns and routes out of doors stand on one world
# (kanto_handoff geo: each zone's origin, dev/builders/town_maps/kalos_geo.json; assets/3d/kalos/_world.json from
# dev/tools/ds_seamless_bake.py kalos), walked with no screen between them over the maps' own edges, X's own camera kept;
# gatehouses, caves, rooms, the Wild Zones and Hyperspace keep their doors. Options > Gameplay > "Seamless world".
#   bash dev/checks/run.sh kalos_seamless    (SEAM_SHOTS=<folder>: the pictures either side of each seam)
exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
exec(open("dev/checks/ds_seamless_lib.py", encoding="utf-8").read())

FLAGS = save_flags("kalos_playthrough", drop=("beat_kalos_champion", "hall_of_fame"))
check(len(FLAGS) > 100, "the story's blockers from the Kalos playthrough save: %d flags" % len(FLAGS))
ITEMS = ("HM_CUT", "HM_STRENGTH", "HM_SURF", "HM_FLY", "HM_WATERFALL", "ROLLER_SKATES")
BADGES = ("BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG")
PAIRS = [("VANIVILLE_TOWN", "KALOS_ROUTE_1"), ("KALOS_ROUTE_1", "AQUACORDE_TOWN"), ("AQUACORDE_TOWN", "KALOS_ROUTE_2"),
         ("SANTALUNE_CITY", "KALOS_ROUTE_3"), ("CAMPHRIER_TOWN", "KALOS_ROUTE_7"), ("CYLLAGE_CITY", "KALOS_ROUTE_8"), ("KALOS_ROUTE_14", "LAVERRE_CITY")]
SHUT = ("WILD_ZONE_1", "HYPERSPACE_LUMIOSE_CITY", "SANTALUNE_FOREST", "CONNECTING_CAVE", "GLITTERING_CAVE", "REFLECTION_CAVE")
CHAINS = [("vaniville", ["VANIVILLE_TOWN", "KALOS_ROUTE_1", "AQUACORDE_TOWN", "KALOS_ROUTE_2"]),
          ("santalune", ["KALOS_ROUTE_3", "SANTALUNE_CITY", "KALOS_ROUTE_4"]), ("r22", ["SANTALUNE_CITY", "KALOS_ROUTE_22"]),
          ("camphrier", ["KALOS_ROUTE_5", "CAMPHRIER_TOWN", "KALOS_ROUTE_7"]), ("cyllage", ["AMBRETTE_TOWN", "KALOS_ROUTE_8", "CYLLAGE_CITY", "KALOS_ROUTE_10"]),
          ("coumarine", ["AZURE_BAY", "KALOS_ROUTE_12", "COUMARINE_CITY"]), ("laverre", ["KALOS_ROUTE_14", "LAVERRE_CITY"]),
          ("r15", ["KALOS_ROUTE_15", "KALOS_ROUTE_16"]), ("couriway", ["COURIWAY_TOWN", "KALOS_ROUTE_18"]),
          ("lumiose", ["LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST"])]
story.story_flags["kalos_version"] = "X"   # (the version asked at the start)
ds_region("KALOS", "kalos", FLAGS, ITEMS, BADGES, "VANIVILLE_TOWN", PAIRS, SHUT, CHAINS, 38)
print("##### %d failures" % len(fails))
