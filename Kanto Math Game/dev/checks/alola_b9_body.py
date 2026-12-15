# Alola batch 9 (main, 11-30) - Ula'ula's north: Route 15's sea and islands, Route 16 (+ the Center, the Aether Base),
# Ula'ula Meadow, Route 17 (+ the police station), Po Town (walls from its own placed models, the hedge holes) and the
# Shady House's eleven rooms and roof; USUM parts 19-20: Plumeria, Grimsley's Sharpedo Jet, Faba, the gate grunts, the
# passwords, Guzma and the Buginium Z, Nanu and Acerola, Gladion at the Aether House, Nanu's grand trial in Malie City.
# Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b9
import json
import os as _os
from src.states.overworld.walk_town import WalkTownState as _WTS   # noqa: F401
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
PLACES = ("ALOLA_ROUTE_15", "ALOLA_ROUTE_16", "ULAULA_MEADOW", "ALOLA_ROUTE_17", "PO_TOWN")


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return [c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag]


print("1) the maps, their scenes and rooms")
for key in PLACES:
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key
          and _os.path.exists("assets/3d/alola/A_%s.npz" % key), f"{key}: field set {_geo[key]['world']}, its scene")
P = _tm["PO_TOWN"]
SHADY = {"shady", "shady_n", "shady_e", "shady_w", "shady_nw", "shady_2f", "shady_nw2", "shady_w2", "shady_sw2", "shady_boss", "roof"}
check(SHADY | {"center"} <= set(P.get("rooms", {})), f"Po Town: the Shady House's eleven rooms and roof, the Center ({len(P['rooms'])})")
check({"center", "aether_base"} <= set(_tm["ALOLA_ROUTE_16"].get("rooms", {})) and "police" in _tm["ALOLA_ROUTE_17"].get("rooms", {}),
      "Route 16's Center and Aether Base, Route 17's police station")
_po_open = sum(r.count(".") + r.count('"') for r in P["art"])
_house = P["art"][50][7]   # (a house west of the main road, rows 45-63: shut by its own model)
check(1300 < _po_open < 1800 and _house == "c", f"Po Town walled by its own models ({_po_open} open tiles; a house shut)")
check(len(P.get("warps", [])) == 8 and all(w["kind"] == "hedge" for w in P["warps"]), "Po Town's four hedge holes, both ways")
_sh = P["rooms"]["shady"]
check(_sh["exits"].get("z") == "OUT:11,8" and _sh["exits"].get("v") == "OUT:20,13" and P.get("back_doors") == [[11, 8]],
      "the Shady House: its front door and the southwest door to the pool yard")
_pads = sum(len(P["rooms"][r].get("links", {})) for r in ("shady", "shady_n", "shady_2f", "roof"))
check(_pads == 6, f"the hall's two doors into the north room, 2F's balcony door and the roof's two ends ({_pads} pads)")
_r15 = _tm["ALOLA_ROUTE_15"]
_isl = _r15["art"][20][25]   # (the big island west of the Surf Association: shut, the sea round it open)
check(_isl == "c" and sum(r.count("o") for r in _r15["art"]) > 5000, "Route 15's sea open round its islands")

print("2) the ways between them")
want = {"ALOLA_ROUTE_16": {"ULAULA_MEADOW", "ALOLA_ROUTE_15"}, "ALOLA_ROUTE_15": {"ALOLA_ROUTE_16", "TAPU_VILLAGE"},
        "ULAULA_MEADOW": {"ALOLA_ROUTE_16", "ALOLA_ROUTE_17"}, "ALOLA_ROUTE_17": {"ULAULA_MEADOW", "PO_TOWN"},
        "PO_TOWN": {"ALOLA_ROUTE_17"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
_e16 = sum(1 for k in _tm["ALOLA_ROUTE_16"]["edge_to"] if int(k.split(",")[1]) == _geo["ALOLA_ROUTE_16"]["h"] - 1)
_e15 = sum(1 for k in _r15["edge_to"] if int(k.split(",")[1]) == 0)
check(_e16 > 10 and _e15 > 10, f"Route 16 and Route 15 meet across the sea ({_e16} / {_e15} tiles)")
check(any(b["until"]["condition"] == ["al_r17_gate_a", "al_r17_gate_b"] for b in _tm["ALOLA_ROUTE_17"].get("barred", [])),
      "Po Town's gate opens once its two grunts are beaten")
check(any(b["until"]["condition"] == ["al_guzma_shady"] for b in P.get("barred", [])), "Po Town's front barricade (round by the hedge)")

print("3) walking: Po Town's hedge hole, Route 16 onto Route 15")
st = walked("PO_TOWN", (10, 79))
check(getattr(st, "area_key", None) == "PO_TOWN", f"Po Town walks ({type(st).__name__})")
if getattr(st, "area_key", None) == "PO_TOWN":
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b9_01_po_town.png")
    go(0, -1)
    settle(30)
    _p = tuple(getattr(getattr(g.current_state, "run", None), "player", (0, 99)))
    check(_p[1] < 77, f"through the hedge hole by the gate ({_p})")
_sand = next((x, y) for y, r in enumerate(_tm["ALOLA_ROUTE_16"]["art"]) for x, c in enumerate(r) if c == "v")
st = walked("ALOLA_ROUTE_16", (_sand[0], _sand[1] - 1))
for _ in range(3):
    if getattr(g.current_state, "area_key", None) != "ALOLA_ROUTE_16":
        break
    go(0, 1)
settle(60)
st = g.current_state
check(getattr(st, "area_key", None) == "ALOLA_ROUTE_15", f"down the beach onto Route 15 ({type(st).__name__}, {getattr(st, 'area_key', None)})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b9_02_route15.png")

print("4) trainers")
for area in ("ALOLA_ROUTE_15", "ALOLA_ROUTE_16", "ULAULA_MEADOW", "ALOLA_ROUTE_17"):
    pool = {e.get("spot_name") or e["name"] for e in _sp[area]["trainer_pool"]}
    check(sorted(_tm[area].get("trainer_spots") or []) == sorted(pool), f"{area}: every pool trainer stands on the map ({len(pool)})")
_spots_all = list(P.get("trainer_spots") or []) + [n for r in P["rooms"].values() for n in (r.get("trainer_spots") or [])]
_pool = [e.get("spot_name") or e["name"] for e in _sp["PO_TOWN"]["trainer_pool"]]
check(sorted(_spots_all) == sorted(_pool), f"Po Town and the Shady House: every grunt has his own spot ({len(_pool)})")
_rp = {e["name"]: e for e in _sp["PO_TOWN"]["trainer_pool"]}
check(_rp["Office Worker Royce"].get("when_flags") == ["al_guzma_shady"], "Royce comes out after Guzma")
_g17 = _sp["ALOLA_ROUTE_17"]["trainer_pool"]
check([e.get("victory_flag") for e in _g17[3:]] == ["al_r17_gate_a", "al_r17_gate_b"], "the gate's two grunts")
_dean = next(e for e in _sp["ULAULA_MEADOW"]["trainer_pool"] if e["name"] == "Golfer Dean")
check(_dean["rewards"].get("FLAME_ORB") == 1 and not any(o.get("text") == "SEARCH THE FLOWERS" for o in _sp["ULAULA_MEADOW"]["route_menu"]),
      "Golfer Dean's Flame Orb (the menu's flower search gone)")

print("5) the story")
_pl = _ev(_r15["people"], "al_plumeria_r15")
check(len(_pl) == 1 and _pl[0]["event"]["battle"]["team"] == [42, 758] and _pl[0]["event"]["battle"]["levels"] == [37, 38],
      "Plumeria at the Aether House (Golbat 37, Salazzle 38)")
check(len(_ev(_r15["people"], "al_ride_sharpedo")) == 1, "Grimsley on the beach: Sharpedo Jet")
check(len(_ev(_tm["ULAULA_MEADOW"]["people"], "al_meadow_faba")) == 1, "Faba on the meadow's walkway")
check(len(_ev(_tm["ALOLA_ROUTE_16"]["rooms"]["center"]["people"], "al_r16_cafe")) == 1, "the Center's cafe grunt (Moomoo Milk)")
_q = [c for c in _opts_of(P["rooms"]["shady_2f"]["people"]) if (c.get("event") or {}).get("quiz_flag") == "al_shady_pass"]
check(len(_q) == 1 and len(_q[0]["event"]["quiz"]) == 3
      and any(b["until"]["condition"] == ["al_shady_pass"] for b in P["rooms"]["shady_2f"].get("barred", [])),
      "the balcony door's grunt: three passwords")
_gz = _ev(P["rooms"]["shady_boss"]["people"], "al_guzma_shady")
check(len(_gz) == 1 and _gz[0]["event"]["battle"]["team"] == [768, 284, 127] and _gz[0]["event"]["battle"]["levels"] == [41, 41, 41],
      "Guzma in his room (Golisopod, Masquerain, Pinsir Lv. 41)")
check(len(_ev(P["rooms"]["shady_boss"]["people"], "al_buginium")) == 1, "the chest: the Buginium Z")
check(len(_ev(P["people"], "al_po_nanu")) == 1, "Nanu and Acerola outside after Guzma")
_ah = _tm["ALOLA_ROUTE_15"]["rooms"]["aether_house"]["people"]
_gl = _ev(_ah, "al_gladion_house")
check(len(_gl) == 1 and _gl[0]["event"]["battle"]["team"] == [42, 571, 772] and len(_ev(_ah, "al_nanu_call")) == 1,
      "the Aether House: Lillie taken, Gladion's battle, Nanu's call")
_nn = _ev(_tm["MALIE_CITY"]["people"], "al_nanu_grand_trial")
check(len(_nn) == 1 and _nn[0]["event"]["battle"]["team"] == [302, 552, 2011]
      and _nn[0]["event"]["battle"]["held"] == [None, None, "DARKINIUM_Z"], "Nanu's grand trial in Malie (UM 154)")
_dk = _ev(_tm["MALIE_CITY"]["people"], "al_darkinium")
check(len(_dk) == 1 and _dk[0]["event"]["give_badge"] == "ULAULA_STAMP" and not _sp["MALIE_CITY"].get("has_gym"),
      "the Darkinium Z and the Ula'ula stamp (Malie's menu-era gym gone)")
_st = open("src/world/story.py", encoding="utf-8").read()
check('("ULAULA_STAMP", "AMULET_COIN")' in _st and "ULAUA_STAMP" not in _st, "story.py pairs the stamp by its right name")

print("6) wild Pokemon and music")
for key, sid in (("ALOLA_ROUTE_16", "559"), ("ALOLA_ROUTE_17", "22"), ("ULAULA_MEADOW", "670")):
    check(_sp[key].get("day_pool_percentages") == key + "_DAY_PERCENTAGES" and sid in _ad.get(key + "_PERCENTAGES", {}),
          f"{key}: Ultra Sun + Ultra Moon's own table ({sid} in it)")
# Sharpedo Jet's sea rocks (12-09): Ultra Moon's twelve on Route 15, barred till Grimsley's Sharpedo Jet, each its own
# model (the scene re-exported without them, so a smashed one is gone)
_rk = [b for b in _r15.get("barred", []) if str(b.get("look", "")).startswith("prop:sm_r15_rock_")]
check(len(_rk) == 12 and all(b["until"]["condition"] == ["al_ride_sharpedo"] for b in _rk)
      and all(_os.path.exists("assets/3d/unova/prop_%s.npz" % b["look"][5:]) for b in _rk)
      and all(_r15["art"][b["tiles"][0][1]][b["tiles"][0][0]] == "o" for b in _rk),
      "Route 15: twelve sea rocks on the water, barred till Sharpedo Jet, each Ultra Moon's own model")
story.inventory["LAPRAS_PADDLE"] = 1
story.story_flags.pop("al_ride_sharpedo", None)
_st = town("ALOLA_ROUTE_15", (59, 34), None, face=(0, -1))
_held = (59, 32) in _st.barred and not _st._open((79, 86))
story.story_flags["al_ride_sharpedo"] = True
_st = town("ALOLA_ROUTE_15", (59, 34), None, face=(0, -1))
check(_held and (59, 32) not in _st.barred and _st._open((79, 86)),
      "a sea rock stops you till Sharpedo Jet; then it's smashed, the channel past the south islands open")

_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("PO_TOWN") == "nj_t03" and _os.path.exists("assets/audio/music/alola/nj_t03.ogg")
      and _mu["areas"].get("ULAULA_MEADOW") == "nj_r_05", "Po Town's own track; the routes' and meadow's")
print(f"\n##### {len(fails)} failures")
