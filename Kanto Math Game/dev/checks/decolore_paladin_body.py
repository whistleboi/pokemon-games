# The Decolore Islands, D7 (12-21): Paladin Island and its fields, cut from one island: every edge tile onto the next one, walked over the seam, ground
# under every tile, everyone and everything within reach, the rooms.
#   bash dev/checks/run.sh decolore_paladin
AREAS = ("PALADIN_ISLAND", "PALADIN_FIELDS")
CHAIN = ["PALADIN_ISLAND", "PALADIN_FIELDS", "PALADIN_ISLAND"]
DOCK = (46, 97)
FLAGS = ("dc_pa_in", "dc_pa_meet", "decolore_morana", "dc_pa_snow", "dc_pa_light", "dc_pa_sign", "dc_pa_r1", "dc_pa_r2", "dc_pa_r3", "paladin_tournament_won", "dc_pa_bye", "dc_pa_done")
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("##### %d failures" % len(fails))
