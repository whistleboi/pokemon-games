# Alola's open-world pilot (12-18, Systems 2 - Jordan: "Can you work on alola as a 3d-to-open pilot?"): Melemele's towns
# and routes out of doors are one world, as Ultra Moon lays them on one grid (assets/3d/alola/_world.json, from
# dev/tools/paldea_seamless_bake.py alola), walked with no screen between them and the camera yours, as in Hisui, Galar and
# Paldea; rooms, caves and the places on their own grid keep their doors. Options > Gameplay > "Seamless world".
# src/world/seamless.py, src/world/third_cam.game_cam. Method: kanto_handoff/alola_check/open_world/METHOD.md.
#   bash dev/checks/run.sh alola_open_world    (SEAM_SHOTS=<folder>: the pictures either side of each seam)
import json
import os

exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
from src.world import day_light, rides, third_cam

g.dungeon_routes = True
g.walk_towns = True
g.live3d_headless = True
story.starting_region = "ALOLA"
story.story_flags["alola_version"] = "MOON"
story.autosave = False
story.current_area_key = "IKI_TOWN"   # (the region is read from where you are)
story.prefs.pop("seamless_world", None)
story.story_flags["al_ilima_trial"] = True   # (Route 2's barricade to Route 3 comes down after the trial)

print("the island's world file:")
W = json.load(open("assets/3d/alola/_world.json", encoding="utf-8"))
check(len(W) >= 36 and {"melemele", "akala", "ulaula", "poni"} <= {v["world"] for v in W.values()},
      "%d outdoor scenes placed on their islands' grids (%d grids)" % (len(W), len({v["world"] for v in W.values()})))
check(W["A_IKI_TOWN"]["at"] == [128, 84] and W["A_ALOLA_ROUTE_1"]["at"] == [160, 135], "Iki Town's south gate meets Route 1 (world row 134 / 135)")
check(seamless.crossing(g, "IKI_TOWN", "ALOLA_ROUTE_1") is False and third_cam.game_cam(g), "switched off: crossings load as before, the game's own camera")
story.prefs["seamless_world"] = True
check(seamless.on(g) and third_cam.game_cam(g),
      "on: still Alola's own game camera (Jordan 12-18: \"keep their camera settings ... but have the maps be seamless\")")
check(all(seamless.open_world(g, k) for k in ("IKI_TOWN", "ALOLA_ROUTE_1", "HAUOLI_CITY", "HAUOLI_OUTSKIRTS", "ALOLA_ROUTE_2", "ALOLA_ROUTE_3", "KALAE_BAY"))
      and not any(seamless.open_world(g, k) for k in ("VERDANT_CAVERN", "TEN_CARAT_HILL", "IKI_TOWN_ROOM_39", "MELEMELE_MEADOW", "HAUOLI_CEMETERY")),
      "towns and routes join; caves, rooms and the places on their own grid keep their doors")
pairs = [("IKI_TOWN", "ALOLA_ROUTE_1"), ("ALOLA_ROUTE_1", "HAUOLI_OUTSKIRTS"), ("HAUOLI_OUTSKIRTS", "HAUOLI_CITY"),
         ("HAUOLI_CITY", "ALOLA_ROUTE_2"), ("ALOLA_ROUTE_2", "ALOLA_ROUTE_3"), ("ALOLA_ROUTE_3", "IKI_TOWN"), ("ALOLA_ROUTE_3", "KALAE_BAY")]
check(all(b in seamless.ways(g, a) and a in seamless.ways(g, b) for a, b in pairs), "the island's seams both ways: %d pairs" % len(pairs))

OUT = os.environ.get("SEAM_SHOTS")
walk = [("IKI_TOWN", "ALOLA_ROUTE_1"), ("ALOLA_ROUTE_1", "HAUOLI_OUTSKIRTS"), ("HAUOLI_OUTSKIRTS", "HAUOLI_CITY"),
        ("HAUOLI_CITY", "ALOLA_ROUTE_2"), ("ALOLA_ROUTE_2", "ALOLA_ROUTE_3"), ("ALOLA_ROUTE_3", "IKI_TOWN")]
print("round the island: Iki Town, Route 1, the outskirts, Hau'oli, Route 2, Route 3, Iki Town:")
times = []
try:
    enter("IKI_TOWN", "MAHALO_TRAIL")
    for i, (a, b) in enumerate(walk):
        yaw0 = third_cam.view_yaw(g.current_state)
        t = cross(a, b, OUT and OUT + "/alola_%d_%%s.png" % (i + 1))
        if i == 0:
            check(third_cam.game_cam(g) and abs(third_cam.view_yaw(g.current_state) - yaw0) < 1e-6,
                  "over the seam: the game's camera, not turned by itself (%.1f / %.1f)" % (yaw0, third_cam.view_yaw(g.current_state)))
        times.append(t)
        check(t is not None and t < 3.0, "%s -> %s: arrival under 3 s" % (a, b))
    print("   (arrivals %s s)" % ", ".join("%.2f" % t for t in times if t is not None))
except Exception as e:
    import traceback
    traceback.print_exc()
    check(False, "walking round the island: %s %s" % (type(e).__name__, e))

print("the map you walk into is the one the old way loads:")
try:
    st = g.current_state
    here = st.area_key
    grid = lambda s: tuple(getattr(s, "rows", None) or tuple(map(tuple, s.run.floor.tiles)) if hasattr(s, "run") else s.rows)
    seen = (grid(st), dict(getattr(st, "exits", None) or st.run.floor.exits), rides.active(st), day_light.of_state(st), st._guide_spot())
    st2 = enter(here, walk[-1][0])   # (come in from the same side)
    again = (grid(st2), dict(getattr(st2, "exits", None) or st2.run.floor.exits), rides.active(st2), day_light.of_state(st2), st2._guide_spot())
    for i, what in enumerate(("its walk grid", "its exits and doors", "the ride", "the light of the hour", "the Journal's marker")):
        check(seen[i] == again[i], "%s: %s the same%s" % (here, what, "" if seen[i] == again[i] else " (%r / %r)" % (seen[i], again[i])))
except Exception as e:
    import traceback
    traceback.print_exc()
    check(False, "the same map: %s %s" % (type(e).__name__, e))

print("the other islands: Akala, Ula'ula, Poni (their story gates open):")
for f in ("al_hotel_lillie", "al_lana_trial", "al_r6_grunt", "al_battle_royal", "al_sophocles_trial"):
    story.story_flags[f] = True
ISLANDS = [("akala", ["HEAHEA_CITY", "ALOLA_ROUTE_4", "PANIOLA_TOWN"]), ("akala", ["HEAHEA_CITY", "ALOLA_ROUTE_6", "ROYAL_AVENUE", "ALOLA_ROUTE_7"]),
           ("konikoni", ["ALOLA_ROUTE_9", "KONIKONI_CITY"]), ("hano", ["HANO_GRAND_RESORT", "HANO_BEACH"]), ("memorial", ["AKALA_OUTSKIRTS", "MEMORIAL_HILL"]),
           ("ulaula", ["MALIE_CITY", "ALOLA_ROUTE_11", "ALOLA_ROUTE_12"]), ("tapu", ["TAPU_VILLAGE", "ALOLA_ROUTE_15", "ALOLA_ROUTE_16"]),
           ("poni", ["PONI_WILDS", "ANCIENT_PONI_PATH", "PONI_BREAKER_COAST", "PONI_GROVE", "PONI_PLAINS", "PONI_COAST"])]
isle_times = []
for n, (isle, ch) in enumerate(ISLANDS):
    story.story_flags["beat_alola_champion"] = isle == "poni"   # (Poni Grove's gate; elsewhere it'd bring Mom's call to move on)
    story.current_area_key = ch[0]
    try:
        m = seamless._tm(g, ch[0])
        enter(ch[0], next((v for v in m["exits"].values() if isinstance(v, str) and v != ch[1]), ch[1]))
        for i, (a, b) in enumerate(zip(ch, ch[1:])):
            t = cross(a, b, OUT and OUT + "/%s_%d%d_%%s.png" % (isle, n, i + 1))
            isle_times.append(t)
            check(t is not None and t < 3.0, "%s -> %s: arrival under 3 s" % (a, b))
            if t is None or story.current_area_key != b:
                break
    except Exception as e:
        import traceback
        traceback.print_exc()
        check(False, "walking %s: %s %s" % (isle, type(e).__name__, e))
story.story_flags["beat_alola_champion"] = False
print("   (arrivals %s s)" % ", ".join("%.2f" % t for t in isle_times if t is not None))

print("##### %d failures" % len(fails))
