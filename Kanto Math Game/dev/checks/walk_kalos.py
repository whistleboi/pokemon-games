
story.badges = {"KALOS": []}
story.inventory = {}
story.story_flags = {"visited_VANIVILLE_TOWN": True}
story.defeated_trainers = {}
story.starting_region = "KALOS"
R, S = "KALOS", "VANIVILLE_TOWN"
seen = report("start", S, set())
# (12-06: Kalos's HMs are story gifts, not Badge gifts - each given where X gives it, as the walked game does: Cut in the
#  Parfum Palace garden, Rock Smash in Ambrette, Strength from Grant, Surf after Korrina's Mega battle, Fly from Sycamore
#  once you hold the Mega Ring, Waterfall from Shauna on Route 19; Lysandre Cafe's password from its two grunts; the TMV
#  Pass to Kiloude from Sycamore after the title)
steps = [("BUG", {}, "BUG"), ("Parfum Palace", {"visited_PARFUM_PALACE": True}, None, ["HM_CUT"]),
         ("CLIFF", {"xy_strength_got": True}, "CLIFF", ["HM_ROCK_SMASH", "HM_STRENGTH"]),
         ("RUMBLE", {"xy_korrina_mega_battled": True, "xy_surf": True, "xy_mega_ring_got": True, "xy_fly": True}, "RUMBLE",
          ["HM_SURF", "HM_FLY"]),
         ("PLANT", {}, "PLANT"), ("VOLTAGE", {}, "VOLTAGE"), ("FAIRY", {}, "FAIRY"),
         ("PSYCHIC", {}, "PSYCHIC"), ("Lysandre Cafe", {"xy_cafe_grunt_1": True, "xy_cafe_grunt_2": True}, None),
         ("Flare stopped", {"geosenge_flare_cleared": True}, None),
         ("Route 19", {"xy_waterfall": True}, None, ["HM_WATERFALL"]),
         ("ICEBERG", {}, "ICEBERG"), ("champion", {"beat_kalos_champion": True, "xy_tmv_pass": True}, None, ["TMV_PASS"])]   # (Sycamore's TMV Pass at the station)
for title, flags, b, *hms_ in steps:
    story.story_flags.update(flags)
    for _hm in (hms_[0] if hms_ else []):
        story.inventory[_hm] = 1
    if b:
        badge(R, b)
    seen = report(title, S, seen)
print("HMs:", sorted(k for k in story.inventory if k.startswith("HM_")))

# ---- areas expansion (areas_02_kalos.patch; 12-01: the menu Maison went - it's Kiloude's walked room)
KALOS_NEW = ["KALOS_ROUTE_20", "KALOS_ROUTE_21", "KALOS_ROUTE_22", "KILOUDE_CITY", "AZURE_BAY",
             "SEA_SPIRITS_DEN", "BATTLE_CHATEAU", "LYSANDRE_LABS", "KALOS_POWER_PLANT"]
expansion_check("kalos expansion", KALOS_NEW, S)
_pass = story.inventory.pop("TMV_PASS", 0)   # (the pass comes with the title: without it, as before it)
gate_check("kiloude gate", ["KILOUDE_CITY", "SEA_SPIRITS_DEN"], S, "beat_kalos_champion")
story.inventory["TMV_PASS"] = _pass   # (the Pokemon Village: X walks
#  it from Route 20 before the League - only its Unknown Dungeon waits for the title)
print("    ok   " if "POKEMON_VILLAGE" in links("KALOS_ROUTE_20") else "   FAIL ", "Route 20 leads to Pokemon Village")
_b = story.badges["KALOS"]; story.badges["KALOS"] = []
_early, _ = reach(S)
print("    ok   " if "KALOS_ROUTE_22" in _early and "VICTORY_ROAD_KALOS" not in _early else "   FAIL ", "Route 22 open from the start, Victory Road still needs the Iceberg Badge")
story.badges["KALOS"] = _b
