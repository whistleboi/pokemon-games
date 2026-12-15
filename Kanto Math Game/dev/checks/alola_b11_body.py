# Alola batch 11 (main, 12-01) - Poni. Part b (section 7): Vast Poni Canyon, its caves and the trial. Part a: Seafolk Village (+ the Center and three ships), Poni Wilds (with its
# beach), Ancient Poni Path (+ Hapu's house), Poni Breaker Coast, the Ruins of Hope, Exeggutor Island; USUM parts 22-24:
# Gladion's ship from Aether, Mina, Hapu and Machamp Shove, Hapu made kahuna, the Pinsir and the second flute, the path's
# grunts and Plumeria's Poisonium Z. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b11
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
PLACES = ("SEAFOLK_VILLAGE", "PONI_WILDS", "ANCIENT_PONI_PATH", "PONI_BREAKER_COAST", "EXEGGUTOR_ISLAND")


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return [c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag]


print("1) the maps, their scenes and rooms")
for key in PLACES + ("RUINS_OF_HOPE",):
    m = _tm.get(key) or {}
    gk = "HOPE_FRONT" if key == "RUINS_OF_HOPE" else key
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[gk]["h"] and pic == "sm_ground/A_%s.png" % gk
          and _os.path.exists("assets/3d/alola/A_%s.npz" % gk), f"{key}: field set {_geo[gk]['world']}, its scene")
S_ = _tm["SEAFOLK_VILLAGE"]
check({"center", "restaurant", "huntail", "steelix"} <= set(S_.get("rooms", {}))
      and sum(1 for p in S_["rooms"]["center"]["people"] if isinstance(p, dict) and p.get("action") == "HEAL") == 1,
      "Seafolk: the Center (its nurse) and three ships")
P = _tm["ANCIENT_PONI_PATH"]
_hp = P["rooms"]["hapu"]["exits"]
check(sum(1 for t in _hp.values() if str(t).startswith("OUT:")) == 3, f"Hapu's house: its three doors out, each its own ({_hp})")
check({"hall", "shrine"} <= set(_tm["RUINS_OF_HOPE"].get("rooms", {})), "the Ruins of Hope: hall and shrine")

print("2) the ways between them")
want = {"SEAFOLK_VILLAGE": {"PONI_WILDS"}, "PONI_WILDS": {"SEAFOLK_VILLAGE", "ANCIENT_PONI_PATH"},
        "ANCIENT_PONI_PATH": {"PONI_WILDS", "PONI_BREAKER_COAST", "VAST_PONI_CANYON"},
        "PONI_BREAKER_COAST": {"ANCIENT_PONI_PATH", "RUINS_OF_HOPE"}, "RUINS_OF_HOPE": {"PONI_BREAKER_COAST"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
_gl = [c for c in _opts_of(_tm["AETHER_PARADISE"]["people"]) if (c.get("event") or {}).get("travel") == "SEAFOLK_VILLAGE"]
check(len(_gl) == 1 and _gl[0]["condition"] == ["al_aether2_done"], "Gladion's ship from Aether's docks once batch 10 is done")
_bt = [c for c in _opts_of(S_["people"]) if (c.get("event") or {}).get("travel") == "EXEGGUTOR_ISLAND"]
_bk = [c for c in _opts_of(_tm["EXEGGUTOR_ISLAND"]["people"]) if (c.get("event") or {}).get("travel") == "SEAFOLK_VILLAGE"]
check(len(_bt) == 1 and len(_bk) == 1, "the chief's boat to Exeggutor Island and back")
check(any(b["until"]["condition"] == ["al_path_plumeria"] for b in P.get("barred", [])), "the path north held by grunts till Plumeria")

print("3) walking: the wilds down into Seafolk Village")
W = _tm["PONI_WILDS"]
_ex = next((x, y) for y, r in enumerate(W["art"]) for x, c in enumerate(r) if c == "e")
st = walked("PONI_WILDS", (_ex[0], _ex[1] - 1))
for _ in range(3):
    if getattr(g.current_state, "area_key", None) != "PONI_WILDS":
        break
    go(0, 1)
settle(60)
st = g.current_state
check(getattr(st, "area_key", None) == "SEAFOLK_VILLAGE", f"into Seafolk Village ({type(st).__name__}, {getattr(st, 'area_key', None)})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b11_01_seafolk.png")

print("4) trainers")
for area in ("PONI_WILDS", "ANCIENT_PONI_PATH", "PONI_BREAKER_COAST"):
    pool = {e.get("spot_name") or e["name"] for e in _sp[area]["trainer_pool"]}
    check(sorted(_tm[area].get("trainer_spots") or []) == sorted(pool), f"{area}: every pool trainer stands on the map ({len(pool)})")
_jl = next(e for e in _sp["PONI_WILDS"]["trainer_pool"] if e["name"] == "Dancer Julia")
check(_jl["team"] == [741, 741, 741, 741] and _jl["levels"] == [46] * 4, "Dancer Julia's four Oricorio (Ultra Moon's own team)")

print("5) the story")
check(len(_ev(S_["people"], "al_seafolk_mina")) == 1, "Mina on the Wailord ship's roof")
check(len(_ev(P["people"], "al_hapu_met")) == 1 and _ev(P["people"], "al_hapu_met")[0]["event"]["also_flags"] == ["al_ride_machamp"],
      "Hapu rides off; her grandmother's Machamp Shove")
check(len(_ev(_tm["RUINS_OF_HOPE"]["rooms"]["hall"]["people"], "al_hope_hapu")) == 1, "the Ruins of Hope: Hapu made kahuna")
_E = _tm["EXEGGUTOR_ISLAND"]
check(len(_ev(_E["people"], "al_pinsir_1")) == 1 and len(_ev(_E["people"], "al_pinsir_2")) == 1, "two Pinsir on the Exeggutor")
_fl = sorted(list(c["event"]["gift_item"])[0] for c in _ev(_E["people"], "al_poni_flute"))
check(_fl == ["MOON_FLUTE", "SUN_FLUTE"], "the second flute by your side")
_g2 = _ev(P["people"], "al_path_grunt2")
check(len(_ev(P["people"], "al_path_grunt1")) == 1 and len(_g2) == 1 and len(_g2[0]["event"]["battle"]["team"]) == 5,
      "the path's two grunts (one with five Pokemon)")
_pl = _ev(P["people"], "al_path_plumeria")
check(len(_pl) == 1 and _pl[0]["event"]["gift_item"] == {"POISONIUM_Z": 1}, "Plumeria calls them off: the Poisonium Z")

print("6) wild Pokemon and music")
for key, sid in (("PONI_WILDS", "676"), ("EXEGGUTOR_ISLAND", "2017")):
    check(_sp[key].get("day_pool_percentages") == key + "_DAY_PERCENTAGES" and sid in _ad.get(key + "_PERCENTAGES", {}),
          f"{key}: Ultra Sun + Ultra Moon's own table ({sid} in it)")
_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("SEAFOLK_VILLAGE") == "nj_t04" and _mu["areas"].get("PONI_WILDS") == "nj_r_06"
      and all(_os.path.exists("assets/audio/music/alola/%s.ogg" % n) for n in ("nj_t04", "nj_r_06")), "Seafolk's and Poni's own tracks")
print("7) part b: Vast Poni Canyon")
V = _tm["VAST_PONI_CANYON"]
pic = (V.get("roofs") or {}).get("_picture", {}).get("f", "")
check(pic == "sm_ground/A_VAST_PONI_CANYON.png" and _os.path.exists("assets/3d/alola/A_VAST_PONI_CANYON.npz"), "the canyon: walkable, its scene")
check({"cave1", "cave2", "cave2b", "cave3", "trial"} <= set(V.get("rooms", {})), "its three caves (the second's east end) and the trial site")
_outs_n = sum(1 for r in V["rooms"].values() for t in r["exits"].values() if str(t).startswith("OUT:"))
check(_outs_n == 8, f"the caves' eight doors back onto the canyon, each its own ({_outs_n})")
check(len(V.get("warps", [])) == 4 and len(V["rooms"]["cave1"].get("warps", [])) == 2 and len(V["rooms"]["cave3"].get("warps", [])) == 2,
      "the canyon's ledges, the first cave's gap, the third cave's slide")
check(all(V["rooms"][r].get("wild_tables") for r in ("cave1", "cave2", "cave2b", "cave3")), "each cave its own wild table")
check(set(V["exits"].values()) == {"ANCIENT_PONI_PATH"}, "the canyon's way back to the path (the altar's stairs: batch 12)")
_urs = _ev(V["people"], "al_canyon_urs")
check(len(_urs) == 2 and all(c["event"]["battle"]["team"] == [803] and c["event"]["battle"]["levels"] == [49] for c in _urs),
      "Dulse / Soliera's Poipole Lv. 49 by side")
check(len(_ev(V["people"], "al_canyon_lillie")) == 1, "Lillie's Max Revive")
_k = [c["event"]["battle"] for c in _ev(V["rooms"]["trial"]["people"], "al_kommoo_trial")]
check(len(_k) == 1 and _k[0]["team"] == [784] and _k[0]["levels"] == [49] and len(_k[0]["totem"]["aura"]) == 5
      and _k[0]["totem"]["ally"]["id"] == 715 and _k[0]["totem"]["ally2"]["id"] == 212,
      "Totem Kommo-o Lv. 49 (aura +1 all, Noivern then Scizor)")
check(len(_ev(V["rooms"]["trial"]["people"], "al_trial_jangmoo")) == 1 and len(_ev(V["rooms"]["trial"]["people"], "al_dragonium")) == 1,
      "the Jangmo-o, the Hakamo-o, the Dragonium Z")
_all = list(V.get("trainer_spots") or []) + [n for r in V["rooms"].values() for n in (r.get("trainer_spots") or [])]
check(sorted(_all) == sorted(e["name"] for e in _sp["VAST_PONI_CANYON"]["trainer_pool"]),
      f"the canyon's {len(_all)} trainers, cave by cave")
check(not _sp["VAST_PONI_CANYON"].get("area_boss") and _sp["VAST_PONI_CANYON"].get("day_pool_percentages") == "VAST_PONI_CANYON_DAY_PERCENTAGES"
      and _mu["areas"].get("VAST_PONI_CANYON") == "nj_canyon", "the menu-era boss gone; its own wild table and track")
st = walked("VAST_PONI_CANYON", (67, 108))
check(getattr(st, "area_key", None) == "VAST_PONI_CANYON", f"the canyon walks ({type(st).__name__})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b11_02_canyon.png")
# (12-06, Jordan: Mina greets you from the Wailord ship's roof, USUM part 22 - drawn up there, the camera looking up at her)
_sv12 = json.load(open("assets/data/town_maps.json", encoding="utf-8"))["SEAFOLK_VILLAGE"]
_mina12 = [c for o in _sv12["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and c.get("text") == "Mina"]
_sc12 = [s for s in _sv12.get("scenes") or [] if s.get("flag") == "al_seafolk_mina"]
check(_mina12 and all((c.get("perch") or [0, 0, -99])[2] > -8 for c in _mina12) and _sc12 and len(_sc12[0]["cast"][0]["look"]) == 3,
      "Mina on the Wailord ship's roof, the camera looking up at her for her greeting")
print(f"\n##### {len(fails)} failures")
