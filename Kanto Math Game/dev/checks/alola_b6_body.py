# Alola batch 6 (main, 11-30): Akala's south - Diglett's Tunnel, Route 9 (+ the police station), Konikoni City (+ 13 rooms),
# Memorial Hill, Akala Outskirts, the Ruins of Life's approach, the Hano Grand Resort (+ its lobby), walkable from Ultra
# Moon's own floor, walls and 3D scenes; USUM parts 11-13's story: the research lab, the tunnel's grunts, Looker, Olivia's
# letter, Faba, Plumeria, Olivia's grand trial, Faba's invitation. Screenshots: dev/checks/out/alola_b6_*.png.
# Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b6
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
PLACES = ("DIGLETTS_TUNNEL", "ALOLA_ROUTE_9", "KONIKONI_CITY", "MEMORIAL_HILL", "AKALA_OUTSKIRTS", "RUINS_OF_LIFE",
          "HANO_GRAND_RESORT")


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
K = _tm["KONIKONI_CITY"]
check({"center", "boutique", "salon", "olivia", "olivia_2f", "restaurant", "restaurant_2", "restaurant_3", "house_120",
       "house_121", "house_122", "house_153", "house_154"} <= set(K.get("rooms", {})), f"Konikoni's rooms ({len(K.get('rooms', {}))})")
_c = K["rooms"]["center"]["people"]
check(sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "HEAL") == 1
      and sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "SHOP") == 2, "Konikoni's Pokemon Center: nurse + 2 clerks")
check("police" in _tm["ALOLA_ROUTE_9"].get("rooms", {}) and "lobby" in _tm["HANO_GRAND_RESORT"].get("rooms", {}),
      "Route 9's police station, the Hano Grand Resort's lobby")

print("2) the ways between them")
want = {"HEAHEA_CITY": {"DIGLETTS_TUNNEL", "HANO_GRAND_RESORT"},
        "DIGLETTS_TUNNEL": {"HEAHEA_CITY", "ALOLA_ROUTE_9", "KONIKONI_CITY"},
        "ALOLA_ROUTE_9": {"DIGLETTS_TUNNEL", "KONIKONI_CITY", "MEMORIAL_HILL"},
        "KONIKONI_CITY": {"ALOLA_ROUTE_9", "DIGLETTS_TUNNEL"}, "MEMORIAL_HILL": {"ALOLA_ROUTE_9", "AKALA_OUTSKIRTS"},
        "AKALA_OUTSKIRTS": {"MEMORIAL_HILL", "RUINS_OF_LIFE"}, "RUINS_OF_LIFE": {"AKALA_OUTSKIRTS"},
        "HANO_GRAND_RESORT": {"HEAHEA_CITY", "HANO_BEACH"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
for key in ("HEAHEA_CITY", "KONIKONI_CITY", "HANO_GRAND_RESORT"):
    tos = {o["target_area"] for o in _sp[key].get("travel_options", [])}
    check(set(_tm[key]["exits"].values()) <= tos, f"{key}'s ways are in its travel_options")
check(not any(_sp[k].get("on_enter_event") for k in ("DIGLETTS_TUNNEL", "KONIKONI_CITY", "AKALA_OUTSKIRTS")),
      "the menu-era battles on entering the tunnel / Konikoni / the Outskirts are gone (walked now)")
_kk = _tm["KONIKONI_CITY"]["art"]
_r9 = _geo["ALOLA_ROUTE_9"]
_dx, _dz = _r9["origin"][0] - _geo["KONIKONI_CITY"]["origin"][0], _r9["origin"][1] - _geo["KONIKONI_CITY"]["origin"][1]
_both = sum(1 for y, r in enumerate(_tm["ALOLA_ROUTE_9"]["art"]) for x, c in enumerate(r) if c in '."'
            and 0 <= y + _dz < len(_kk) and 0 <= x + _dx < len(_kk[0]) and _kk[y + _dz][x + _dx] in '."')
check(_both == 0, f"Konikoni and Route 9 don't both keep the same ground ({_both} tiles on both maps)")

print("3) walking: Heahea into Diglett's Tunnel, Konikoni onto Route 9")
story.story_flags.update({"al_grand_trial": True, "al_heahea_lillie": True, "al_heahea_tourist": True, "al_hotel_lillie": True,
                          "al_lana_trial": True, "al_burnet_lab": True})
H = _tm["HEAHEA_CITY"]
gate = next((x, y) for y, r in enumerate(H["art"]) for x, c in enumerate(r) if c == "i")
t = town("HEAHEA_CITY", (gate[0], gate[1] - 1), face=(0, 1))
if isinstance(t, _WTS):
    for _ in range(3):
        if getattr(g.current_state, "area_key", None) != "HEAHEA_CITY" or not hasattr(g.current_state, "step"):
            break
        go(0, 1)
    settle(60)
    st = g.current_state
    check(getattr(st, "area_key", None) == "DIGLETTS_TUNNEL", f"into Diglett's Tunnel ({type(st).__name__}, {getattr(st, 'area_key', None)})")
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b6_01_tunnel.png")
else:
    check(False, f"Heahea City walks ({type(t).__name__})")
gate = next((x, y) for y, r in enumerate(K["art"]) for x, c in enumerate(r) if c == "g")
t = town("KONIKONI_CITY", (gate[0], gate[1] - 1), face=(0, 1))
if isinstance(t, _WTS):
    for _ in range(3):
        if getattr(g.current_state, "area_key", None) != "KONIKONI_CITY" or not hasattr(g.current_state, "step"):
            break
        go(0, 1)
    settle(60)
    st = g.current_state
    check(getattr(st, "area_key", None) == "ALOLA_ROUTE_9", f"onto Route 9 ({type(st).__name__}, {getattr(st, 'area_key', None)})")
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b6_02_route9.png")
else:
    check(False, f"Konikoni City walks ({type(t).__name__})")

print("4) trainers: Ultra Moon's teams, stood on the maps")
_want = {"DIGLETTS_TUNNEL": {"Worker Jeff": ([2008, 2008], [22, 22])}, "ALOLA_ROUTE_9": {"Police Officer Haruki": ([507], [24])},
         "MEMORIAL_HILL": {"Madame Sayuri": ([676, 764], [24, 24])}, "AKALA_OUTSKIRTS": {"Black Belt Kenji": ([739], [25])}}
for area, ts in _want.items():
    pool = {e["name"]: e for e in _sp[area]["trainer_pool"]}
    for n, (team, lv) in ts.items():
        e = pool.get(n) or {}
        check(e.get("team") == team and e.get("levels") == lv and n in (_tm[area].get("trainer_spots") or []),
              f"{area}: {n} {e.get('team')} Lv. {e.get('levels')}, on the map")
    check(sorted(_tm[area].get("trainer_spots") or []) == sorted(pool), f"{area}: every pool trainer stands on the map")

print("5) the story")
_lab = [c for c in H["rooms"]["lab"].get("scenes", []) if c.get("flag") == "al_burnet_lab"]
check(len(_lab) == 1 and _lab[0]["condition"] == ["al_mallow_trial", "not:al_burnet_lab"], "the research lab: Kukui and Burnet, after Mallow's trial")
check(any(b["until"]["condition"] == ["al_burnet_lab"] for b in H.get("barred", [])) and
      any(b["until"]["condition"] == ["al_olivia_trial"] for b in H.get("barred", [])),
      "Heahea: the tunnel after the lab, Hano after Olivia's grand trial")
D = _tm["DIGLETTS_TUNNEL"]
_g1, _g2 = _ev(D["people"], "al_tunnel_grunt1"), _ev(D["people"], "al_tunnel_grunts")
check(len(_g1) == 1 and len(_g2) == 1 and _g1[0]["event"]["battle"]["team"] == [23] and _g2[0]["event"]["battle"]["team"] == [757],
      "the tunnel's grunts: Ekans, then Salandit (Lv. 23)")
check(len(_ev(D["people"], "al_tunnel_ether")) == 1 and any(b["until"]["condition"] == ["al_tunnel_grunts"] for b in D.get("barred", [])),
      "Hau's Max Ether; the way to Route 9 opens once the grunts are beaten")
from src.world import story_events as _se
check(_se.get("al_r9_looker")["gift_item"] == {"THUNDER_STONE": 1}
      and any((c.get("cast") or [{}])[0].get("then") == "event:al_r9_looker" for c in _tm["ALOLA_ROUTE_9"].get("scenes", [])),
      "Route 9: Looker's Thunder Stone")
_lt = _ev(K["rooms"]["olivia"]["people"], "al_olivia_letter")
check(len(_lt) == 1 and _lt[0]["event"]["gift_item"] == {"MAX_POTION": 1}, "Olivia's shop: Probopass's letter and Max Potion")
_fg = _ev(_tm["MEMORIAL_HILL"]["people"], "al_faba_grunt")
check(len(_fg) == 1 and _fg[0]["event"]["battle"]["team"] == [2002] and _fg[0]["condition"][0] == "al_olivia_letter",
      "Memorial Hill: Faba and the grunt's Alolan Raticate, after the letter")
O = _tm["AKALA_OUTSKIRTS"]
_pl = _ev(O["people"], "al_plumeria")
check(len(_pl) == 1 and _pl[0]["event"]["battle"]["team"] == [42, 757] and _pl[0]["event"]["battle"]["levels"] == [26, 27]
      and any(b["until"]["condition"] == ["al_plumeria"] for b in O.get("barred", [])), "the Outskirts: Plumeria blocks the ruins")
R = _tm["RUINS_OF_LIFE"]
_ol = _ev(R["people"], "al_olivia_trial")
check(len(_ol) == 1 and _ol[0]["event"]["battle"]["team"] == [347, 345, 7044] and _ol[0]["event"]["battle"]["held"][2] == "ROCKIUM_Z",   # (12-01: Midnight Lycanroc 7044, as Ultra Moon has her)
      "Olivia's grand trial: Anorith, Lileep, Lycanroc with the Rockium Z")
_rz = _ev(R["people"], "al_rockium")
check(len(_rz) == 1 and _rz[0]["event"]["gift_item"] == {"ROCKIUM_Z": 1} and _rz[0]["event"]["give_badge"] == "AKALA_STAMP",
      "the Rockium Z and the Akala stamp")
check(any(c.get("action") == "HEAL" for c in _opts_of(R["people"])), "Lillie heals your team at the ruins")
_hf = _ev(_tm["HANO_GRAND_RESORT"]["rooms"]["lobby"]["people"], "al_hano_faba")
check(len(_hf) == 1 and _hf[0]["event"]["travel"] == "AETHER_PARADISE" and _hf[0]["condition"] == ["al_olivia_trial"],
      "the Hano lobby: Faba's boat to Aether Paradise after the grand trial")
from src.states.overworld import common as _cm
story.current_area_key = "RUINS_OF_LIFE"
try:
    st = _cm._start_event_battle(g, "RUINS_OF_LIFE", dict(_ol[0]["event"]["battle"]), "al_olivia_trial")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or getattr(st, "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot] == [(347, 27), (345, 27), (7044, 28)], f"Olivia's battle starts: {[(p.id, p.level) for p in _ot]}")
except Exception as e:
    check(False, f"Olivia's battle starts ({e!r})")

print("5b) the beaches (floor kind 6 is their sand)")
for key in ("HEAHEA_BEACH", "HANO_BEACH"):
    sand = sum(r.count("s") for r in _tm[key]["art"])
    check(sand > 500 and _os.path.exists("assets/3d/alola/A_%s.npz" % key), f"{key}: {sand} tiles of sand to walk, its scene")
HB = _tm["HEAHEA_BEACH"]
check(set(HB["exits"].values()) == {"HEAHEA_CITY"} and sum(1 for c in _opts_of(HB["people"]) if c.get("text") == "Pyukumuku") == 4,
      "Heahea Beach: in from the city's road; four Pyukumuku block the stairs to the hotel loop")
_ms = sorted((c["event"]["course"], c["event"]["travel"]) for c in _opts_of(HB["people"]) if (c.get("event") or {}).get("minigame") == "mantine_surf")
check(_ms == [(1, "BIG_WAVE_BEACH"), (2, "ULAULA_BEACH")], f"Mantine Surf from Heahea Beach: back to Big Wave Beach, on to Ula'ula ({_ms})")
check(_tm["HANO_BEACH"]["exits"] == {"<": "HANO_GRAND_RESORT"} and len(_tm["HANO_BEACH"].get("trainer_spots") or []) == 6,
      "Hano Beach: from the resort, its six trainers")

print("6) wild Pokemon and music from the file")
for key, sid in (("DIGLETTS_TUNNEL", "2008"), ("MEMORIAL_HILL", "708"), ("AKALA_OUTSKIRTS", "759")):
    a = _sp[key]
    check(a.get("day_pool_percentages") == key + "_DAY_PERCENTAGES" and sid in _ad.get(key + "_PERCENTAGES", {}),
          f"{key}: Ultra Sun + Ultra Moon's own table ({sid} in it)")
_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("KONIKONI_CITY") == "nj_c03" and _mu["areas"].get("RUINS_OF_LIFE") == "nj_ruin"
      and all(_os.path.exists("assets/audio/music/alola/%s.ogg" % n) for n in ("nj_c03", "nj_ruin", "mj_s01")),
      "Konikoni's, the ruins' and the USUM-only building's own tracks")

print(f"\n##### {len(fails)} failures")
