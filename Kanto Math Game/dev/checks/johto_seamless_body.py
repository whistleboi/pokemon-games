# Johto seamless (12-18, Systems 2 - Jordan: "Yes all": Johto, Sinnoh, Unova and Kalos seamless as Alola, each keeping its
# own game camera). SoulSilver lays every outdoor zone on one world matrix: those towns and routes are one world
# (assets/3d/johto/_world.json, from dev/tools/ds_seamless_bake.py johto), walked with no screen between them; gatehouses,
# caves and rooms keep their doors. Options > Gameplay > "Seamless world". Method: kanto_handoff/alola_check/open_world/METHOD.md.
#   bash dev/checks/run.sh johto_seamless    (SEAM_SHOTS=<folder>: the pictures either side of each seam)
import json
import os

exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
from src.world import day_light, rides, third_cam

g.dungeon_routes = True
g.walk_towns = True
g.live3d_headless = True
story.starting_region = "JOHTO"
story.autosave = False
story.current_area_key = "NEW_BARK_TOWN"
story.prefs.pop("seamless_world", None)
# (the story's blockers out of the way, as late in the story: Elm's lab done, the Sudowoodo, the Rocket guards, Clair)
for f in ("received_starter_johto", "has_johto_starter", "received_pokedex_johto", "met_mr_pokemon", "got_miracle_seed_johto_route_32",
          "defeated_sudowoodo", "rocket_hq_cleared", "radio_tower_cleared", "johto_beat_clair", "ampharos_cured", "jasmine_explained",
          "johto_lyra_lesson", "johto_lyra_after", "johto_rival_met_in_lab", "defeated_rival_cherrygrove", "johto_elm_number",
          "johto_gent_tour", "johto_police_scene", "defeated_rival_azalea", "johto_azalea_rocket", "slowpoke_well_cleared",
          "kurt_went_to_well", "johto_lyra_daycare", "johto_elm_number_scene", "johto_lyra_lesson_scene", "beat_theater_grunt",
          "defeated_rival_burned_tower", "johto_strength_hiker", "nugget_bridge_moved", "johto_mom_morning", "johto_lyra_morning",
          "got_hm_surf_theater", "got_hm_cut_johto", "got_hm_strength_mortar", "got_hm_whirlpool_lance"):
    story.story_flags[f] = True
story.inventory["HM_SURF"] = 1   # (Olivine's west edge is sea: Route 40 by Surf, as in the game)
story.badges = {"KANTO": [], "JOHTO": ["ZEPHYR", "HIVE", "PLAIN", "FOG", "STORMBADGE", "MINERAL", "GLACIER", "RISING"]}

print("the world file:")
W = json.load(open("assets/3d/johto/_world.json", encoding="utf-8"))
check(len(W) >= 38 and {v["world"] for v in W.values()} == {"johto"}, "%d outdoor zones on SoulSilver's world matrix" % len(W))
check(W["T20"]["at"] == [672, 384] and W["R29"]["at"][0] + W["R29"]["size"][0] == 672, "New Bark's west edge meets Route 29's east edge")
check(seamless.crossing(g, "NEW_BARK_TOWN", "JOHTO_ROUTE_29") is False and third_cam.game_cam(g), "switched off: crossings load as before, the game's own camera")
story.prefs["seamless_world"] = True
check(seamless.on(g) and third_cam.game_cam(g), "on: still SoulSilver's own camera (Jordan 12-17 settings kept)")
check(all(seamless.open_world(g, k) for k in ("NEW_BARK_TOWN", "JOHTO_ROUTE_29", "CHERRYGROVE_CITY", "JOHTO_ROUTE_30", "VIOLET_CITY", "GOLDENROD_CITY"))
      and not any(seamless.open_world(g, k) for k in ("UNION_CAVE", "SPROUT_TOWER", "DARK_CAVE", "ILEX_FOREST", "NATIONAL_PARK")),
      "towns and routes join; caves, forests, towers and parks keep their doors")
check("VIOLET_CITY" not in seamless.ways(g, "JOHTO_ROUTE_31") and "JOHTO_ROUTE_36" not in seamless.ways(g, "VIOLET_CITY"),
      "gatehouses stay: Route 31 and Route 36 still go through their gates into Violet")
pairs = [("NEW_BARK_TOWN", "JOHTO_ROUTE_29"), ("JOHTO_ROUTE_29", "CHERRYGROVE_CITY"), ("CHERRYGROVE_CITY", "JOHTO_ROUTE_30"),
         ("JOHTO_ROUTE_30", "JOHTO_ROUTE_31"), ("JOHTO_ROUTE_39", "OLIVINE_CITY"), ("JOHTO_ROUTE_42", "MAHOGANY_TOWN"),
         ("JOHTO_ROUTE_45", "BLACKTHORN_CITY"), ("NEW_BARK_TOWN", "KANTO_ROUTE_27")]
check(all(b in seamless.ways(g, a) and a in seamless.ways(g, b) for a, b in pairs), "seams both ways: %d pairs" % len(pairs))

OUT = os.environ.get("SEAM_SHOTS")
CHAINS = [("newbark", ["NEW_BARK_TOWN", "JOHTO_ROUTE_29", "CHERRYGROVE_CITY", "JOHTO_ROUTE_30", "JOHTO_ROUTE_31"]),
          ("violet", ["VIOLET_CITY", "JOHTO_ROUTE_32"]), ("azalea", ["AZALEA_TOWN", "JOHTO_ROUTE_33"]),
          ("goldenrod", ["GOLDENROD_CITY", "JOHTO_ROUTE_34"]),
          ("ecruteak", ["JOHTO_ROUTE_35", "JOHTO_ROUTE_36", "JOHTO_ROUTE_37", "ECRUTEAK_CITY"]),
          ("olivine", ["JOHTO_ROUTE_38", "JOHTO_ROUTE_39", "OLIVINE_CITY", "JOHTO_ROUTE_40", "JOHTO_ROUTE_41", "CIANWOOD_CITY"]),
          ("mahogany", ["JOHTO_ROUTE_42", "MAHOGANY_TOWN", "JOHTO_ROUTE_44"]), ("rage", ["JOHTO_ROUTE_43", "LAKE_OF_RAGE"]),
          ("blackthorn", ["BLACKTHORN_CITY", "JOHTO_ROUTE_45", "JOHTO_ROUTE_46"]),
          ("safari", ["JOHTO_ROUTE_47", "JOHTO_ROUTE_48", "SAFARI_ZONE_GATE"]),
          ("kanto", ["KANTO_ROUTE_27", "KANTO_ROUTE_26"]), ("silver", ["KANTO_ROUTE_28", "MT_SILVER_CITY"])]
times = []
first = True
for n, (name, ch) in enumerate(CHAINS):
    story.current_area_key = ch[0]
    try:
        m = seamless._tm(g, ch[0])
        enter(ch[0], next((v for v in m["exits"].values() if isinstance(v, str) and v != ch[1]), ch[1]))
        for i, (a, b) in enumerate(zip(ch, ch[1:])):
            yaw0 = third_cam.view_yaw(g.current_state)
            t = cross(a, b, OUT and OUT + "/%s_%d_%%s.png" % (name, i + 1))
            times.append(t)
            check(t is not None and t < 3.0, "%s -> %s: arrival under 3 s" % (a, b))
            if first and t is not None:
                first = False
                check(third_cam.game_cam(g) and abs(third_cam.view_yaw(g.current_state) - yaw0) < 1e-6,
                      "over the seam: the game's camera, not turned by itself (%.1f / %.1f)" % (yaw0, third_cam.view_yaw(g.current_state)))
            if t is None or story.current_area_key != b:
                break
    except Exception as e:
        import traceback
        traceback.print_exc()
        check(False, "walking %s: %s %s" % (name, type(e).__name__, e))
print("   (arrivals %s s)" % ", ".join("%.2f" % t for t in times if t is not None))

print("the map you walk into is the one the old way loads:")
try:
    st = g.current_state
    here, came = st.area_key, story.last_area_key
    grid = lambda s: tuple(getattr(s, "rows", None) or tuple(map(tuple, s.run.floor.tiles)) if hasattr(s, "run") else s.rows)
    seen = (grid(st), dict(getattr(st, "exits", None) or st.run.floor.exits), rides.active(st), day_light.of_state(st), st._guide_spot())
    st2 = enter(here, came)
    again = (grid(st2), dict(getattr(st2, "exits", None) or st2.run.floor.exits), rides.active(st2), day_light.of_state(st2), st2._guide_spot())
    for i, what in enumerate(("its walk grid", "its exits and doors", "the ride", "the light of the hour", "the Journal's marker")):
        a_, b_ = (seen[i], again[i]) if i < 4 else (seen[i] and seen[i][1], again[i] and again[i][1])   # (the marker: where it leads)
        check(a_ == b_, "%s: %s the same%s" % (here, what, "" if a_ == b_ else " (%r / %r)" % (a_, b_)))
except Exception as e:
    import traceback
    traceback.print_exc()
    check(False, "the same map: %s %s" % (type(e).__name__, e))

print("##### %d failures" % len(fails))
