# Sinnoh seamless (12-18, Systems 2 - Jordan: "Yes all"): Platinum lays every outdoor zone on one world matrix; those towns and
# routes are one world (assets/3d/sinnoh/_world.json, dev/tools/ds_seamless_bake.py sinnoh - a map that is a crop of its zone
# stands where its crop does), walked with no screen between them, Platinum's own camera kept; gatehouses, caves, the Battle
# Zone's ferry and rooms keep their doors. Options > Gameplay > "Seamless world". kanto_handoff/alola_check/open_world/METHOD.md.
#   bash dev/checks/run.sh sinnoh_seamless    (SEAM_SHOTS=<folder>: the pictures either side of each seam)
exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
exec(open("dev/checks/ds_seamless_lib.py", encoding="utf-8").read())

FLAGS = ("has_sinnoh_starter", "received_starter_sinnoh", "received_pokedex_sinnoh", "sinnoh_route202_lesson", "sinnoh_rowan_walked_up",
         "sinnoh_starly_driven_off", "defeated_rival_sinnoh_starter", "sinnoh_visited_rival_home", "sinnoh_got_parcel", "sinnoh_parcel_delivered",
         "galactic_jubilife_cleared", "windworks_cleared", "sinnoh_r205_girl", "galactic_eterna_cleared", "received_hm_cut", "met_roark",
         "sinnoh_beat_gardenia", "sinnoh_beat_fantina", "defeated_rival_hearthome", "sinnoh_secretpotion", "defeated_rival_pastoria",
         "sinnoh_pastoria_bomb", "sinnoh_pastoria_bomb_warned", "sinnoh_valor_grunt_beaten", "sinnoh_valor_cynthia_came",
         "galactic_lake_valor_cleared", "galactic_lake_verity_cleared", "galactic_lake_acuity_cleared", "galactic_warehouse_cleared",
         "sinnoh_warehouse_guards_beaten", "sinnoh_warehouse_looker", "sinnoh_veilstone_wake_scene", "sinnoh_celestic_grunt_beaten",
         "defeated_cyrus_celestic", "galactic_hq_cleared", "spear_pillar_resolved", "sinnoh_r217_maylene", "sinnoh_acuity_barry",
         "coronet_north_side", "volkner_returned_to_gym", "defeated_rival_canalave", "canalave_library_meeting", "delivered_old_charm",
         "galactic_underpass_cleared", "unlocked_sinnoh_badges", "nugget_bridge_moved", "got_poketch", "has_coal_badge")
ITEMS = ("HM_ROCK_SMASH", "HM_CUT", "BICYCLE", "HM_FLY", "HM_SURF", "HM_STRENGTH", "HM_ROCK_CLIMB", "HM_WATERFALL", "HM_DEFOG")
BADGES = ("COAL", "FOREST", "COBBLE", "FEN", "RELIC", "MINE", "ICICLE", "BEACON")
PAIRS = [("TWINLEAF_TOWN", "SINNOH_ROUTE_201"), ("SINNOH_ROUTE_201", "SANDGEM_TOWN"), ("SANDGEM_TOWN", "SINNOH_ROUTE_202"),
         ("SINNOH_ROUTE_202", "JUBILIFE_CITY"), ("JUBILIFE_CITY", "SINNOH_ROUTE_204"), ("FLOAROMA_TOWN", "SINNOH_ROUTE_205"),
         ("CELESTIC_TOWN", "SINNOH_ROUTE_210"), ("PASTORIA_CITY", "SINNOH_ROUTE_213"), ("SINNOH_ROUTE_222", "SUNYSHORE_CITY")]
SHUT = ("OREBURGH_GATE", "ETERNA_FOREST", "MT_CORONET", "WAYWARD_CAVE", "LAKE_VERITY", "GREAT_MARSH", "IRON_ISLAND")
CHAINS = [("twinleaf", ["TWINLEAF_TOWN", "SINNOH_ROUTE_201", "SANDGEM_TOWN", "SINNOH_ROUTE_202", "JUBILIFE_CITY", "SINNOH_ROUTE_203"]),
          ("verity", ["SINNOH_ROUTE_201", "VERITY_LAKEFRONT"]),
          ("floaroma", ["JUBILIFE_CITY", "SINNOH_ROUTE_204", "FLOAROMA_TOWN", "SINNOH_ROUTE_205", "ETERNA_FOREST_OUTSKIRTS", "ETERNA_CITY", "SINNOH_ROUTE_211"]),
          ("oreburgh", ["OREBURGH_CITY", "SINNOH_ROUTE_207", "SINNOH_ROUTE_206"]),
          ("celestic", ["CELESTIC_TOWN", "SINNOH_ROUTE_210", "SOLACEON_TOWN", "SINNOH_ROUTE_209"]), ("r215", ["SINNOH_ROUTE_210", "SINNOH_ROUTE_215"]),
          ("pastoria", ["PASTORIA_CITY", "SINNOH_ROUTE_213", "VALOR_LAKEFRONT", "SINNOH_ROUTE_214", "VEILSTONE_CITY"]),
          ("sendoff", ["SENDOFF_SPRING", "SINNOH_ROUTE_214"]), ("valor", ["VALOR_LAKEFRONT", "SINNOH_ROUTE_222", "SUNYSHORE_CITY", "SINNOH_ROUTE_223"]),
          ("snowpoint", ["SINNOH_ROUTE_216", "SINNOH_ROUTE_217", "ACUITY_LAKEFRONT", "SNOWPOINT_CITY"]),
          ("sandgem", ["SANDGEM_TOWN", "SINNOH_ROUTE_219", "SINNOH_ROUTE_220", "SINNOH_ROUTE_221"]),
          ("fight", ["FIGHT_AREA", "SINNOH_ROUTE_230", "SINNOH_ROUTE_229", "RESORT_AREA"]), ("r228", ["SINNOH_ROUTE_228", "SINNOH_ROUTE_229"]),
          ("survival", ["SINNOH_ROUTE_225", "SURVIVAL_AREA", "SINNOH_ROUTE_226", "SINNOH_ROUTE_227"]),
          ("paradise", ["FLOWER_PARADISE", "SINNOH_ROUTE_224"]), ("league", ["SINNOH_ROUTE_223", "SINNOH_POKEMON_LEAGUE"])]
ds_region("SINNOH", "sinnoh", FLAGS, ITEMS, BADGES, "TWINLEAF_TOWN", PAIRS, SHUT, CHAINS, 54)
print("##### %d failures" % len(fails))
