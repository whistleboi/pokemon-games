# Unova seamless (12-18, Systems 2 - Jordan: "Yes all"): Black 2 lays every outdoor zone on one world matrix; those towns and
# routes are one world (assets/3d/unova/_world.json, dev/tools/ds_seamless_bake.py unova, from dev/tools/unova_world_origins.json),
# walked with no screen between them over the maps' own edges, Black 2's own camera kept; gatehouses, caves and rooms keep
# their doors. Options > Gameplay > "Seamless world". kanto_handoff/alola_check/open_world/METHOD.md.
#   bash dev/checks/run.sh unova_seamless    (SEAM_SHOTS=<folder>: the pictures either side of each seam)
exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
exec(open("dev/checks/ds_seamless_lib.py", encoding="utf-8").read())

FLAGS = save_flags("unova_playthrough", "w1_m", drop=("beat_unova_champion", "unova_past", "unova_version", "w1_", "past_badge_", "hall_of_fame"))
check(len(FLAGS) > 100, "the story's blockers from the Black 2 playthrough save: %d flags" % len(FLAGS))
ITEMS = ("HM_CUT", "BICYCLE", "HM_STRENGTH", "HM_FLY", "HM_SURF", "HM_WATERFALL", "HM_DIVE")
BADGES = ("BASIC", "TOXIC", "INSECT", "BOLT", "QUAKE", "JET", "LEGEND", "WAVE")
PAIRS = [("NUVEMA_TOWN", "UNOVA_ROUTE_1"), ("UNOVA_ROUTE_1", "ACCUMULA_TOWN"), ("STRIATON_CITY", "UNOVA_ROUTE_3"),
         ("DRIFTVEIL_CITY", "UNOVA_ROUTE_6"), ("LACUNOSA_TOWN", "UNOVA_ROUTE_13"), ("FLOCCESY_TOWN", "UNOVA_ROUTE_20"), ("HUMILAU_CITY", "UNOVA_ROUTE_22")]
SHUT = ("PINWHEEL_FOREST", "CHARGESTONE_CAVE", "TWIST_MOUNTAIN", "CASTELIA_SEWERS", "RELIC_CASTLE", "VIRBANK_COMPLEX")
CHAINS = [("nuvema", ["NUVEMA_TOWN", "UNOVA_ROUTE_1", "ACCUMULA_TOWN"]), ("striaton", ["STRIATON_CITY", "UNOVA_ROUTE_3"]),
          ("nacrene", ["NACRENE_CITY", "PINWHEEL_FOREST_OUTSIDE"]), ("resort", ["UNOVA_ROUTE_4", "DESERT_RESORT_ENTRANCE"]),
          ("driftveil", ["DRIFTVEIL_CITY", "UNOVA_ROUTE_6", "CHARGESTONE_CAVE_ENTRANCE"]),
          ("mistralton", ["MISTRALTON_CITY", "UNOVA_ROUTE_7", "TWIST_MOUNTAIN_ENTRANCE"]),
          ("icirrus", ["UNOVA_ROUTE_8", "ICIRRUS_CITY", "DRAGONSPIRAL_TOWER"]), ("lacunosa", ["UNOVA_ROUTE_12", "LACUNOSA_TOWN", "UNOVA_ROUTE_13", "UNDELLA_BAY", "UNDELLA_TOWN"]),
          ("floccesy", ["UNOVA_ROUTE_19", "FLOCCESY_TOWN", "UNOVA_ROUTE_20", "FLOCCESY_RANCH_OUTSIDE"]), ("virbank", ["VIRBANK_CITY", "VIRBANK_COMPLEX_OUTSIDE"]),
          ("humilau", ["UNOVA_ROUTE_21", "HUMILAU_CITY", "UNOVA_ROUTE_22"]), ("lentimas", ["LENTIMAS_TOWN", "REVERSAL_MOUNTAIN"]),
          ("sea", ["P2_LABORATORY", "UNOVA_ROUTE_17", "UNOVA_ROUTE_18"]),
          ("r14", ["UNDELLA_TOWN", "UNOVA_ROUTE_14"], ("beat_unova_champion", "move_offer_unova"))]   # (Route 14 opens after the League, as in Black 2)
story.story_flags["unova_version"] = "BLACK_2"   # (the version asked at the start: Black 2's Unova, not two years ago)
ds_region("UNOVA", "unova", FLAGS, ITEMS, BADGES, "NUVEMA_TOWN", PAIRS, SHUT, CHAINS, 51)
print("##### %d failures" % len(fails))
