# Alola batch 4 (main, 11-30): Akala - Heahea City (+ the Tide Song Hotel, the ferry terminal, the Game Freak building,
# the research lab), Route 4, Paniola Town (+ Kiawe's house), Paniola Ranch (+ the Nursery, Moomoo Paddock), Route 5,
# Brooklet Hill (+ the Totem's den) walkable from Ultra Moon's own floor, walls and 3D scenes; USUM parts 7-8's story:
# Lillie, Dexio / Sina, Hau's fourth battle, Mallow, Gladion, Lana's trial. Screenshots: dev/checks/out/alola_b4_*.png.
# Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b4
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
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
_ad = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))
_sp = _ad["STORY_PROGRESSION"]
PLACES = ("HEAHEA_CITY", "ALOLA_ROUTE_4", "PANIOLA_TOWN", "PANIOLA_RANCH", "ALOLA_ROUTE_5", "BROOKLET_HILL")


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return [c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag]


print("1) the maps, their scenes and rooms")
for key in PLACES:
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key
          and _os.path.exists("assets/3d/alola/A_%s.npz" % key),
          f"{key}: field set {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, its scene")
H = _tm["HEAHEA_CITY"]
check({"ferry", "hotel", "hotel_3f", "hotel_126", "hotel_129", "tourist_bureau", "boutique", "center", "surf_association",
       "gamefreak", "gamefreak_2f", "gamefreak_3f", "gamefreak_office", "aether_office", "lab"} <= set(H.get("rooms", {})),
      f"Heahea's rooms ({len(H.get('rooms', {}))})")
check(H["rooms"]["hotel"]["exits"].get("k") == "ROOM:hotel_3f" and H["rooms"]["hotel_3f"]["exits"].get("k") == "ROOM:hotel",
      "the Tide Song Hotel's lift: lobby <-> 3F hall")
check({"kiawe", "kiawe_2f", "kiawe_112", "kiawe_113", "center"} <= set(_tm["PANIOLA_TOWN"].get("rooms", {})), "Paniola's rooms")
check({"nursery", "paddock"} <= set(_tm["PANIOLA_RANCH"].get("rooms", {})) and "den" in _tm["BROOKLET_HILL"].get("rooms", {})
      and "center" in _tm["ALOLA_ROUTE_5"].get("rooms", {}), "the Nursery, Moomoo Paddock, Route 5's Center, the Totem's den")
for key, rk in (("HEAHEA_CITY", "center"), ("PANIOLA_TOWN", "center"), ("ALOLA_ROUTE_5", "center")):
    _c = _tm[key]["rooms"][rk]["people"]
    check(sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "HEAL") == 1
          and sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "SHOP") == 2, f"{key}'s Pokemon Center: nurse + 2 clerks")

print("2) the ways between them")
want = {"HEAHEA_CITY": {"ALOLA_ROUTE_4", "HEAHEA_BEACH", "ALOLA_ROUTE_6"}, "ALOLA_ROUTE_4": {"HEAHEA_CITY", "PANIOLA_TOWN"},
        "PANIOLA_TOWN": {"ALOLA_ROUTE_4", "PANIOLA_RANCH"},
        "PANIOLA_RANCH": {"PANIOLA_TOWN", "ALOLA_ROUTE_5", "ALOLA_ROUTE_6"},
        "ALOLA_ROUTE_5": {"PANIOLA_RANCH", "BROOKLET_HILL"}, "BROOKLET_HILL": {"ALOLA_ROUTE_5"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
for key in ("HEAHEA_CITY", "PANIOLA_TOWN"):
    tos = {o["target_area"] for o in _sp[key].get("travel_options", [])}
    check(set(_tm[key]["exits"].values()) <= tos, f"{key}'s ways are in its travel_options")
check(not _sp["PANIOLA_TOWN"].get("on_enter_event") and not _sp["ALOLA_ROUTE_5"].get("on_enter_event"),
      "the menu-era battles on entering Paniola / Route 5 are gone (walked now)")
_fr = [c for c in _opts_of(_tm["HAUOLI_CITY"]["rooms"]["marina"]["people"]) if (c.get("event") or {}).get("travel")]
check(len(_fr) == 1 and _fr[0]["event"]["travel"] == "HEAHEA_CITY" and _fr[0]["condition"] == ["al_grand_trial"]
      and _fr[0]["event"]["land"][0] == "ferry", "Hau'oli's marina: the ferry to Heahea after the grand trial")
_fb = [c for c in _opts_of(H["rooms"]["ferry"]["people"]) if (c.get("event") or {}).get("travel")]
check(len(_fb) == 1 and _fb[0]["event"]["travel"] == "HAUOLI_CITY", "Heahea's terminal: the ferry back to Hau'oli")

print("3) walking: Heahea onto Route 4, Route 4 up into Paniola Town")
story.story_flags.update({"al_grand_trial": True, "al_heahea_lillie": True, "al_heahea_tourist": True, "al_hotel_lillie": True})
gate = next((x, y) for y, r in enumerate(H["art"]) for x, c in enumerate(r) if c == "g")
t = town("HEAHEA_CITY", (gate[0] - 1, gate[1]), face=(1, 0))
if isinstance(t, _WTS):
    for _ in range(3):
        if getattr(g.current_state, "area_key", None) != "HEAHEA_CITY" or not hasattr(g.current_state, "step"):
            break
        go(1, 0)
    settle(60)
    st = g.current_state
    check(getattr(st, "area_key", None) == "ALOLA_ROUTE_4", f"onto Route 4 ({type(st).__name__}, {getattr(st, 'area_key', None)})")
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b4_01_route4.png")
else:
    check(False, f"Heahea City walks ({type(t).__name__})")
R4 = _tm["ALOLA_ROUTE_4"]
top = next((x, y) for y, r in enumerate(R4["art"]) for x, c in enumerate(r) if c == "^")
st = walked("ALOLA_ROUTE_4", (top[0], top[1] + 1))
story.story_flags["al_paniola_hau"] = True   # (the walk in, not Hau's scene: that's below)
for _ in range(3):
    if getattr(g.current_state, "area_key", None) != "ALOLA_ROUTE_4":
        break
    go(0, -1)
settle(60)
st = g.current_state
check(getattr(st, "area_key", None) == "PANIOLA_TOWN", f"up into Paniola Town ({type(st).__name__}, {getattr(st, 'area_key', None)})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b4_02_paniola.png")
for key in ("HEAHEA_CITY", "ALOLA_ROUTE_5", "PANIOLA_RANCH", "BROOKLET_HILL"):
    open_ = sum(r.count(".") + r.count('"') + r.count("s") for r in _tm[key]["art"])
    check(open_ > 300, f"{key}: {open_} open tiles from the game's floor and walls")
_h = _tm["HEAHEA_CITY"]["art"]
_r4 = _geo["ALOLA_ROUTE_4"]
_dx = _r4["origin"][0] - _geo["HEAHEA_CITY"]["origin"][0]
_dz = _r4["origin"][1] - _geo["HEAHEA_CITY"]["origin"][1]
_left = sum(1 for y, r in enumerate(_r4["rows"]) for x, c in enumerate(r) if c in '."'
            and 0 <= y + _dz < len(_h) and 0 <= x + _dx < len(_h[0]) and _h[y + _dz][x + _dx] in '."')
check(_left == 0, f"Heahea's crop: Route 4's ground is shut on its map ({_left} left open)")

print("4) trainers: Ultra Moon's teams, stood on the maps")
_want = {"ALOLA_ROUTE_4": {"Bellhop Jody": ([753], [14]), "Collector Bryan": ([446, 371], [14, 14])},
         "PANIOLA_RANCH": {"Madame Elizabeth": ([703], [15]), "Rising Star Micah": ([506, 81], [15, 16])},
         "ALOLA_ROUTE_5": {"Rising Star Lauren": ([629], [17]), "Trial Guide Bronson": ([79, 122], [24, 24])},
         "BROOKLET_HILL": {"Fisherman Carl": ([129, 129, 129], [16, 16, 16]), "Backpacker Mikiko": ([661], [16])}}
for area, ts in _want.items():
    pool = {e["name"]: e for e in _sp[area]["trainer_pool"]}
    for n, (team, lv) in ts.items():
        e = pool.get(n) or {}
        check(e.get("team") == team and e.get("levels") == lv and n in (_tm[area].get("trainer_spots") or []),
              f"{area}: {n} {e.get('team')} Lv. {e.get('levels')}, on the map")
    check(sorted(_tm[area].get("trainer_spots") or []) == sorted(pool), f"{area}: every pool trainer stands on the map")

print("5) the story: Heahea, Paniola, the ranch, Route 5")
_sc = H.get("scenes") or []
check(any(c.get("flag") == "al_heahea_lillie" and c["condition"] == ["al_grand_trial", "not:al_heahea_lillie"] for c in _sc),
      "Heahea: Lillie meets you after the grand trial")
_tour = [c for c in _sc if c.get("flag") == "al_heahea_tourist_seen"]
check(sorted(c["cast"][0]["then"] for c in _tour) == ["event:al_dexio", "event:al_sina"], "Dexio (Sun side) / Sina (Moon side)")
from src.world import story_events as _se
check(_se.get("al_dexio")["battle"]["team"] == [439, 196] and _se.get("al_sina")["battle"]["team"] == [238, 471]
      and _se.get("al_sina")["battle"]["rewards"].get("FULL_RESTORE") == 1, "their teams (Ultra Moon 74 / 75) and the Full Restore")
_hl = _ev(H["rooms"]["hotel"]["people"], "al_hotel_lillie")
check(len(_hl) == 1, "the hotel lobby: Lillie sends you up Route 4")
check(any(b["until"]["condition"] == ["al_hotel_lillie"] for b in H.get("barred", [])), "Route 4 waits till you've seen Lillie")
_hb = _se.get("al_paniola_hau")["battle"]
check(_hb["team_choice"] == {"722": [729, 25, 714, 133], "725": [723, 25, 714, 133], "728": [726, 25, 714, 133]}
      and _hb["held"][0] == "NORMALIUM_Z" and _hb["rewards"].get("DIRE_HIT") == 1,
      "Hau's fourth battle: his starter strong against yours, the Normalium Z; a Dire Hit")
P = _tm["PANIOLA_TOWN"]
check(any((c.get("cast") or [{}])[0].get("then") == "event:al_paniola_hau" for c in P.get("scenes", [])), "Paniola: Hau's scene")
_gr = [c for c in _opts_of(P["people"]) if (c.get("event") or {}).get("battle", {}).get("name") == "Team Skull Grunt"]
check(len(_gr) == 1 and _gr[0]["event"]["battle"]["team"] == [2001] and _gr[0]["event"]["battle"]["levels"] == [14],
      "Paniola's Skull grunt: Alolan Rattata Lv. 14")
check(len(_ev(P["rooms"]["kiawe_2f"]["people"], "al_kiawe_quickball")) == 1, "Kiawe's house: a Magmar's Quick Ball")
RN = _tm["PANIOLA_RANCH"]
_egg = _ev(RN["rooms"]["nursery"]["people"], "al_nursery_egg")
check(len(_egg) == 1 and _egg[0]["event"]["gift_egg"] == 133, "the Nursery's Egg (Eevee)")
_ml = _ev(RN["rooms"]["paddock"]["people"], "al_ride_stoutland")
_ws = _ev(RN["rooms"]["paddock"]["people"], "al_paddock_tauros")
check(len(_ml) == 1 and len(_ws) == 1 and _ws[0]["event"]["battle"]["team"] == [128]
      and _ws[0]["event"]["battle"]["rewards"].get("SCOPE_LENS") == 1, "Moomoo Paddock: Mallow's Stoutland, Wesley's Tauros (Scope Lens)")
R5 = _tm["ALOLA_ROUTE_5"]
_gl = _ev(R5["people"], "al_r5_gladion")
check(len(_gl) == 1 and _gl[0]["event"]["battle"]["team"] == [570, 772, 41] and _gl[0]["event"]["battle"]["levels"] == [17, 18, 17],
      "Route 5: Gladion (Zorua, Type: Null, Zubat)")
_rv = _ev(R5["people"], "al_r5_revives")
check(len(_rv) == 1 and _rv[0]["event"]["gift_item"] == {"REVIVE": 3}, "Hau's three Revives after")
check(any(b["until"]["condition"] == ["al_r5_gladion"] for b in R5.get("barred", [])), "Brooklet Hill after Gladion")
story.story_flags["alola_version"] = "SUN"
story.story_flags["received_starter_alola"] = True
for f in ("al_heahea_tourist", "al_paniola_hau", "al_paniola_hau_seen"):
    story.story_flags.pop(f, None)
_zone = next(c for c in P["scenes"] if c.get("flag") == "al_paniola_hau_seen")["trigger"]["zone"]
st = town("PANIOLA_TOWN", (_zone[0] + 5, _zone[3]), face=(0, -1))
for _ in range(4):
    if type(g.current_state).__name__ in ("TrainerIntroState", "TrainerBattleState"):
        break
    if hasattr(g.current_state, "step") and getattr(g.current_state, "area_key", None) == "PANIOLA_TOWN":
        go(0, -1)
    settle(120)
for _ in range(20):
    if type(g.current_state).__name__ in ("TrainerIntroState", "TrainerBattleState"):
        break
    settle(30)
_hu = getattr(getattr(g.current_state, "next_state", None), "opponent_team", None) or getattr(g.current_state, "opponent_team", None) or []
check([p.id for p in _hu][:1] in ([729], [723], [726]) and len(_hu) == 4,
      f"walking into Paniola: Hau's battle starts ({[(p.id, p.level) for p in _hu]}, {type(g.current_state).__name__})")

print("6) Lana's trial at Brooklet Hill (Jordan 9, 13-14)")
B = _tm["BROOKLET_HILL"]
_lp = _ev(B["people"], "al_lapras_paddle")
check(len(_lp) == 1 and _lp[0]["event"]["gift_item"] == {"LAPRAS_PADDLE": 1}, "Lana registers Lapras at the second lake")
from src.world import hms as _hms
story.inventory.pop("HM_SURF", None)
story.inventory["LAPRAS_PADDLE"] = 1
check(_hms.field(story, "HM_SURF") and _hms.usable(story, "HM_SURF"), "Lapras Paddle swims the water (hms.RIDE_ITEMS)")
_ws = {c["event"]["flag"]: c["event"]["battle"] for c in _opts_of(B["people"]) if c.get("text") == "Splash"}
check(sorted(_ws) == ["al_bh_dew1", "al_bh_dew2", "al_bh_wishi1", "al_bh_wishi2"]
      and _ws["al_bh_wishi1"]["team"] == [746] and _ws["al_bh_wishi2"]["levels"] == [18] and _ws["al_bh_dew1"]["team"] == [751],
      "two splashes in each of the second and third lakes: Dewpider and Wishiwashi")
_spl = [(x, y) for y, r in enumerate(B["art"]) for x, c in enumerate(r) if c == "N"]
check(sum(1 for (x, y) in _spl if _geo["BROOKLET_HILL"]["rows"][y][x] == "o") >= 4, "the splashes are out on the lakes")
_lake = sum(r.count("o") for r in B["art"])
check(_lake > 1000, f"the lakes are water to swim ({_lake} tiles: kind 21)")
check(any(b["until"]["condition"] == ["al_bh_wishi1", "al_bh_wishi2"] for b in B.get("barred", [])),
      "the Captain's Gate opens once both Wishiwashi are beaten")
from src.world import seasons as _sea
story.story_flags.update({"al_bh_wishi1": True, "al_bh_wishi2": True})
_rain = _sea.area_weather(g, "BROOKLET_HILL")
story.story_flags["al_lana_trial"] = True
_after = _sea.area_weather(g, "BROOKLET_HILL")
story.story_flags.pop("al_lana_trial")
check(_rain == "RAIN" and _after != "RAIN" or _rain == "RAIN" and _after in (None, "RAIN") and not _sp["BROOKLET_HILL"].get("weather"),
      f"rain over the hill once both Wishiwashi are beaten ({_rain}), till the trial's done ({_after})")
_den = B["rooms"]["den"]
_tt = [c["event"]["battle"] for c in _ev(_den["people"], "al_lana_trial")]
check(len(_tt) == 1 and _tt[0]["team"] == [752] and _tt[0]["levels"] == [20] and _tt[0]["totem"]["aura"] == {"SPE": 1}
      and _tt[0]["totem"]["ally"]["id"] == 751 and _tt[0]["totem"]["ally2"]["id"] == 284 and _tt[0]["held"] == ["WACAN_BERRY"],
      "Totem Araquanid Lv. 20: aura +1 Speed, allies Dewpider then Masquerain, a Wacan Berry")
from src.states.overworld import common as _cm
story.current_area_key = "BROOKLET_HILL"
try:
    st = _cm._start_event_battle(g, "BROOKLET_HILL", dict(_tt[0]), "al_lana_trial")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or getattr(st, "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot][:1] == [(752, 20)], f"the Totem battle starts: {[(p.id, p.level) for p in _ot]} ({type(st).__name__})")
except Exception as e:
    check(False, f"the Totem battle starts ({e!r})")
_wz = _ev(_den["people"], "al_waterium")
check(len(_wz) == 1 and _wz[0]["event"]["gift_item"] == {"WATERIUM_Z": 1, "SUPER_ROD": 1, "DIVE_BALL": 10},
      "Lana's Waterium Z, Fishing Rod and ten Dive Balls")
for key in ("HEAHEA_CITY", "PANIOLA_RANCH"):
    check(any(b["until"]["condition"] == ["al_lana_trial"] for b in _tm[key].get("barred", [])),
          f"{key}: the ways to Route 6 (and Heahea's east side) wait for Lana's trial")

print("7) wild Pokemon, items and music from the file")
for key, sid in (("ALOLA_ROUTE_4", "749"), ("PANIOLA_RANCH", "128"), ("ALOLA_ROUTE_5", "753"), ("BROOKLET_HILL", "751")):
    a = _sp[key]
    check(a.get("day_pool_percentages") == key + "_DAY_PERCENTAGES" and sid in _ad.get(key + "_PERCENTAGES", {}),
          f"{key}: Ultra Sun + Ultra Moon's own table ({sid} in it)")
_bi = [p["event"]["gift_item"] for p in _opts_of(B["people"]) if p.get("text") == "Poke Ball"]
check({"RARE_CANDY": 1} in _bi and {"NET_BALL": 1} in _bi, f"Brooklet Hill's balls: the Rare Candy, the Net Ball ({len(_bi)})")
_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("HEAHEA_CITY") == "nj_c02" and _mu["areas"].get("PANIOLA_RANCH") == "nj_farm"
      and all(_os.path.exists("assets/audio/music/alola/%s.ogg" % n) for n in ("nj_c02", "nj_r_03", "nj_t02", "nj_farm", "nj_labo02")),
      "Heahea's, the routes', Paniola's and the ranch's own tracks")

print(f"\n##### {len(fails)} failures")
