# Alola batch 8 (main, 11-30) - part a: Malie City (+ 11 rooms, the Outer Cape), Malie Garden, Route 10, Mount Hokulani
# (+ the observatory and its Center), from Ultra Moon's own floor, walls and 3D scenes; USUM parts 15-16: Hau's battle off
# the ferry, Kukui in the garden, Lillie and the legend book, the bus-stop grunts, the Exeggutor Express, Molayne's
# Steelium Z, Sophocles' trial. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b8
import json
import os as _os
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
_ad = json.load(open("assets/alola_area_data.json", encoding="utf-8"))
_sp = _ad["STORY_PROGRESSION"]
PLACES = ("MALIE_CITY", "MALIE_GARDEN", "ALOLA_ROUTE_10", "MOUNT_HOKULANI")


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return [c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag]


print("1) the maps, their scenes and rooms")
for key in PLACES:
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key
          and _os.path.exists("assets/sm_3d/A_%s.npz" % key), f"{key}: field set {_geo[key]['world']}, its scene")
M = _tm["MALIE_CITY"]
check({"ferry", "library", "library_2f", "community", "community_class", "community_market", "boutique", "sushi", "malasada",
       "salon", "center"} <= set(M.get("rooms", {})), f"Malie's rooms ({len(M.get('rooms', {}))})")
H = _tm["MOUNT_HOKULANI"]
check({"observatory", "observatory_hall", "trial_room", "observatory_lab", "center"} <= set(H.get("rooms", {})),
      "Hokulani: the observatory's four rooms and the Center")
for key, rk in (("MALIE_CITY", "center"), ("MOUNT_HOKULANI", "center")):
    _c = _tm[key]["rooms"][rk]["people"]
    check(sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "HEAL") == 1, f"{key}'s Pokemon Center nurse")

print("2) the ways between them")
want = {"MALIE_CITY": {"ALOLA_ROUTE_10", "ALOLA_ROUTE_11", "MALIE_GARDEN"}, "MALIE_GARDEN": {"MALIE_CITY"},
        "ALOLA_ROUTE_10": {"MALIE_CITY", "MOUNT_HOKULANI"}, "MOUNT_HOKULANI": {"ALOLA_ROUTE_10"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
tos = {o["target_area"] for o in _sp["MALIE_CITY"].get("travel_options", [])}
check(set(M["exits"].values()) <= tos and not _sp["MALIE_CITY"].get("on_enter_event") and not _sp["MALIE_GARDEN"].get("on_enter_event"),
      "Malie's ways are in its travel_options; the menu-era arrival battles are gone")
_wk = [c for c in _opts_of(_tm["AETHER_PARADISE"]["rooms"]["conservation"]["people"]) if (c.get("event") or {}).get("travel") == "MALIE_CITY"]
check(len(_wk) == 1 and _wk[0]["event"]["land"][0] == "ferry", "Wicke's ferry lands in Malie's terminal")
check(any(b["until"]["condition"] == ["al_sophocles_trial"] for b in M.get("barred", [])), "Route 11's gate after Sophocles' trial")

print("3) walking: Malie onto Route 10")
story.story_flags.update({"al_aether_tm": True, "al_malie_hau": True})
gate = next((x, y) for y, r in enumerate(M["art"]) for x, c in enumerate(r) if c == "g")
_nb = next(((gate[0] + dx, gate[1] + dy, (-dx, -dy)) for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1))
            if M["art"][gate[1] + dy][gate[0] + dx] in '."'), None)
t = town("MALIE_CITY", _nb[:2], face=_nb[2])
if isinstance(t, _WTS):
    for _ in range(3):
        if getattr(g.current_state, "area_key", None) != "MALIE_CITY" or not hasattr(g.current_state, "step"):
            break
        go(*_nb[2])
    settle(60)
    st = g.current_state
    check(getattr(st, "area_key", None) == "ALOLA_ROUTE_10", f"onto Route 10 ({type(st).__name__}, {getattr(st, 'area_key', None)})")
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b8_01_route10.png")
else:
    check(False, f"Malie walks ({type(t).__name__})")

print("4) trainers")
_want = {"MALIE_GARDEN": {"Sightseer Akali": ([26], [28])}, "ALOLA_ROUTE_10": {"Police Officer Mitchell": ([58], [30])},
         "MOUNT_HOKULANI": {"Veteran Akira": ([2011, 359], [33, 33])}}
for area, ts in _want.items():
    pool = {e["name"]: e for e in _sp[area]["trainer_pool"]}
    for n, (team, lv) in ts.items():
        e = pool.get(n) or {}
        check(e.get("team") == team and e.get("levels") == lv and n in (_tm[area].get("trainer_spots") or []),
              f"{area}: {n} {e.get('team')} Lv. {e.get('levels')}, on the map")
    check(sorted(_tm[area].get("trainer_spots") or []) == sorted(pool), f"{area}: every pool trainer stands on the map")

print("5) the story")
from src.world import story_events as _se
_h = _se.get("al_malie_hau")["battle"]
check(_h["team_choice"]["722"][0] == 729 and _h["team_choice"]["725"][1] == 134 and _h["rewards"].get("LYCANIUM_Z") == 1
      and any((c.get("cast") or [{}])[0].get("then") == "event:al_malie_hau" for c in M.get("scenes", [])),
      "Hau's battle off the ferry (by your starter), the Lycanium Z")
check(any(c.get("flag") == "al_garden_kukui" for c in _tm["MALIE_GARDEN"].get("scenes", [])), "the garden: Kukui")
check(any(c.get("flag") == "al_malie_library" for c in M["rooms"]["library"].get("scenes", [])), "the library: Lillie and the legend")
R10 = _tm["ALOLA_ROUTE_10"]
_g1, _g2 = _ev(R10["people"], "al_bus_grunt1"), _ev(R10["people"], "al_bus_grunts")
check(len(_g1) == 1 and len(_g2) == 1 and _g1[0]["event"]["battle"]["team"] == [228] and _g2[0]["event"]["battle"]["team"] == [42],
      "the bus stop's grunts: Houndour, then Golbat")
check(any(b["until"]["condition"] == ["al_bus_grunts"] for b in R10.get("barred", [])), "the bus up the mountain once they're beaten")
check(len(_ev(H["people"], "al_steelium")) == 1, "Molayne's Steelium Z")
_tr = [c for c in _opts_of(H["rooms"]["trial_room"]["people"]) if (c.get("event") or {}).get("stages")]
_st = _tr[0]["event"]["stages"] if _tr else []
_bt = [s["battle"] for s in _st if s.get("battle")]
check(len(_bt) == 3 and [b["team"][0] for b in _bt] == [239, 125, 777] and _bt[2]["totem"]["aura"] == {"DEF": 2}
      and _bt[2]["totem"]["ally"]["id"] == 227 and _bt[2]["totem"]["ally2"]["id"] == 702,
      "Sophocles' trial: Elekid, Electabuzz, Totem Togedemaru (aura +2 Def, Skarmory / Dedenne)")
check(sum(1 for s in _st if s.get("quiz")) == 3 and any((s.get("gift_item") or {}).get("ELECTRIUM_Z") for s in _st),
      "three Charjabug lines as math questions; the Electrium Z")

print("6) wild Pokemon and music")
for key, sid in (("ALOLA_ROUTE_10", "674"), ("MALIE_GARDEN", "752"), ("MOUNT_HOKULANI", "605")):
    check(_sp[key].get("day_pool_percentages") == key + "_DAY_PERCENTAGES" and sid in _ad.get(key + "_PERCENTAGES", {}),
          f"{key}: Ultra Sun + Ultra Moon's own table ({sid} in it)")
check(_sp["MALIE_CITY"].get("grass_pool_percentages") == "MALIE_CITY_PERCENTAGES" and "2015" in _ad["MALIE_CITY_PERCENTAGES"],
      "the Outer Cape's grass (Alolan Grimer)")
_mu = json.load(open("assets/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("MALIE_CITY") == "nj_c05" and all(_os.path.exists("assets/music/alola/%s.ogg" % n)
                                                         for n in ("nj_c05", "nj_r_05", "xy_sushi")), "Malie's and Route 10's own tracks")

print("7) part b: Ula'ula's south")
PB = ("ALOLA_ROUTE_11", "ALOLA_ROUTE_12", "ALOLA_ROUTE_13", "ULAULA_BEACH", "BLUSH_MOUNTAIN", "TAPU_VILLAGE", "ALOLA_ROUTE_15",
      "ALOLA_ROUTE_14", "THRIFTY_MEGAMART")
for key in PB:
    m = _tm.get(key) or {}
    gk = "MEGAMART" if key == "THRIFTY_MEGAMART" else key
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(pic == "sm_ground/A_%s.png" % gk and _os.path.exists("assets/sm_3d/A_%s.npz" % gk), f"{key}: walkable, its scene")
want = {"ALOLA_ROUTE_11": {"MALIE_CITY", "ALOLA_ROUTE_12"}, "ALOLA_ROUTE_12": {"ALOLA_ROUTE_11", "ALOLA_ROUTE_13", "ULAULA_BEACH",
        "BLUSH_MOUNTAIN"}, "ALOLA_ROUTE_13": {"ALOLA_ROUTE_12", "TAPU_VILLAGE", "HAINA_DESERT"},
        "TAPU_VILLAGE": {"ALOLA_ROUTE_13", "ALOLA_ROUTE_15", "ALOLA_ROUTE_14", "MOUNT_LANAKILA"},
        "ALOLA_ROUTE_14": {"TAPU_VILLAGE", "THRIFTY_MEGAMART"}, "THRIFTY_MEGAMART": {"ALOLA_ROUTE_14"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
tos = {o["target_area"] for o in _sp["TAPU_VILLAGE"].get("travel_options", [])}
check(set(_tm["TAPU_VILLAGE"]["exits"].values()) <= tos, "Tapu Village's ways are in its travel_options")
_r12 = sum(r.count(".") + r.count('"') for r in _tm["ALOLA_ROUTE_12"]["art"])
check(_r12 > 1500 and len(_ev(_tm["ALOLA_ROUTE_12"]["people"], "al_ride_mudsdale")) == 1,
      f"Route 12 walkable over its rough ground ({_r12} tiles); Hapu's Mudsdale")
_gz = _se.get("al_guzma_garden")["battle"]
check(_gz["team"] == [768, 284] and _gz["levels"] == [34, 34]
      and any((c.get("cast") or [{}])[0].get("then") == "event:al_guzma_garden" for c in _tm["MALIE_GARDEN"].get("scenes", [])),
      "Malie Garden: Guzma (Golisopod, Masquerain Lv. 34) after Sophocles' trial")
_kz = sorted(list(c["event"]["gift_item"])[0] for c in _opts_of(_tm["MALIE_GARDEN"]["people"])
             if (c.get("event") or {}).get("flag") == "al_kukui_z")
check(_kz == ["DECIDIUM_Z", "INCINIUM_Z", "PRIMARIUM_Z"], "Kukui's Z-Crystal by your starter")
_ac = _ev(_tm["ALOLA_ROUTE_15"]["rooms"]["aether_house"]["people"], "al_acerola_met")
check(len(_ac) == 1 and len(_ev(_tm["ALOLA_ROUTE_15"]["people"], "al_r15_grunt")) == 1, "the Aether House: Acerola; the grunt at Lillie")
MM = _tm["THRIFTY_MEGAMART"]
_gh = sorted(c["event"]["battle"]["team"][0] for c in _opts_of(MM["people"]) if (c.get("event") or {}).get("battle"))
check(_gh == [92, 93, 94] and len(_ev(MM["people"], "al_mega_fake")) == 1, "the Megamart: Gastly, Haunter, Gengar photos; the false Acerola")
_mk = [c["event"]["battle"] for c in _ev(MM["rooms"]["back_room"]["people"], "al_acerola_trial")]
check(len(_mk) == 1 and _mk[0]["team"] == [778] and _mk[0]["levels"] == [35] and len(_mk[0]["totem"]["aura"]) == 5
      and _mk[0]["totem"]["ally"]["id"] == 354 and _mk[0]["totem"]["ally2"]["id"] == 593,
      "Totem Mimikyu Lv. 35 (aura +1 to all, allies Banette / Jellicent)")
_gm = _ev(_tm["ALOLA_ROUTE_14"]["people"], "al_ghostium")
check(len(_gm) == 1 and _gm[0]["event"]["gift_item"] == {"GHOSTIUM_Z": 1, "DUSK_BALL": 10}, "Acerola's Ghostium Z and ten Dusk Balls")
check(any(b["until"]["condition"] == ["al_acerola_trial"] for b in _tm["ALOLA_ROUTE_13"].get("barred", [])),
      "Haina Desert's barricade after Acerola's trial")
for area, n in (("ALOLA_ROUTE_12", "Collector Andrew"), ("ALOLA_ROUTE_14", "Veteran Brone"), ("BLUSH_MOUNTAIN", "Office Worker Shane")):
    pool = {e["name"] for e in _sp[area]["trainer_pool"]}
    check(n in pool and sorted(_tm[area].get("trainer_spots") or []) == sorted(pool), f"{area}: Ultra Moon's trainers on the map ({n})")
check(_sp["ALOLA_ROUTE_15"]["trainer_pool"] == [] and not _sp["ALOLA_ROUTE_15"].get("on_enter_event"),
      "Route 15's menu-era pool and battle cleared (its own trainers over the water: batch 9)")

print(f"\n##### {len(fails)} failures")
