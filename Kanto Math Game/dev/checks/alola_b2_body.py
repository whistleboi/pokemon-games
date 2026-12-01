# Alola batch 2 (alola-ahead, 11-30): Route 2, Route 3, Kala'e Bay, Hau'oli Cemetery, the Berry Fields, Melemele Meadow,
# Seaward Cave, Verdant Cavern (+ the Totem's den) walkable from Ultra Moon's own floor, walls and 3D scenes; the ways
# between them by the file's warps and shared lines. Screenshots: dev/checks/out/alola_b2_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b2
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
PLACES = ("ALOLA_ROUTE_2", "ALOLA_ROUTE_3", "KALAE_BAY", "HAUOLI_CEMETERY", "MELEMELE_MEADOW", "SEAWARD_CAVE", "VERDANT_CAVERN")

print("1) the maps and their scenes")
for key in PLACES:
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key
          and _os.path.exists("assets/sm_3d/A_%s.npz" % key),
          f"{key}: field set {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, its scene")
R2 = _tm["ALOLA_ROUTE_2"]
check({"berry_fields", "berry_house", "motel", "motel_2f", "house_72", "house_73", "center"} <= set(R2.get("rooms", {})),
      f"Route 2's rooms ({sorted(R2.get('rooms', {}))})")
_c = R2["rooms"]["center"]["people"]
check(sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "HEAL") == 1
      and sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "SHOP") == 2, "Route 2's Pokemon Center: nurse + 2 clerks")
check("den" in _tm["VERDANT_CAVERN"].get("rooms", {}), "Verdant Cavern's Totem den behind its warp")

print("2) the ways between them")
want = {"ALOLA_ROUTE_2": {"HAUOLI_CITY", "ALOLA_ROUTE_3", "VERDANT_CAVERN", "HAUOLI_CEMETERY", "BIG_WAVE_BEACH"},
        "ALOLA_ROUTE_3": {"ALOLA_ROUTE_2", "IKI_TOWN", "KALAE_BAY", "MELEMELE_MEADOW"},
        "MELEMELE_MEADOW": {"ALOLA_ROUTE_3", "SEAWARD_CAVE"}, "SEAWARD_CAVE": {"MELEMELE_MEADOW", "KALAE_BAY"},
        "KALAE_BAY": {"SEAWARD_CAVE", "ALOLA_ROUTE_3"}, "HAUOLI_CEMETERY": {"ALOLA_ROUTE_2"},
        "VERDANT_CAVERN": {"ALOLA_ROUTE_2"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
check(_tm["IKI_TOWN"]["exits"].get("^") == "MAHALO_TRAIL" and _tm["IKI_TOWN"]["exits"].get("u") == "ALOLA_ROUTE_3",
      "Iki Town keeps its way to Mahalo Trail; its east trail climbs to Route 3")
check(_tm["HAUOLI_CITY"]["exits"].get("^") == "ALOLA_ROUTE_2", "Hau'oli's north exit leads to Route 2")

print("3) walking: Hau'oli north onto Route 2")
_h = _tm["HAUOLI_CITY"]
gate = next((x, y) for y, r in enumerate(_h["art"]) for x, c in enumerate(r) if c == "^")
t = town("HAUOLI_CITY", (gate[0], gate[1] + 1), face=(0, -1))
if isinstance(t, _WTS):
    for _ in range(3):   # (go(): waits out the arrival's season message first)
        if getattr(g.current_state, "area_key", None) != "HAUOLI_CITY" or not hasattr(g.current_state, "step"):
            break
        go(0, -1)
    settle(60)
    st = g.current_state
    check(getattr(st, "area_key", None) == "ALOLA_ROUTE_2", f"onto Route 2 ({type(st).__name__}, {getattr(st, 'area_key', None)})")
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b2_01_route2.png")

print("4) the route walker takes the places, rooms as floors")
from src.states.overworld import dungeon as _dg
_m = _dg.with_rooms(dict(R2, floors=None))
check(len(_m.get("floors") or []) >= 8, f"Route 2 + its rooms as floors ({len(_m.get('floors') or [])})")
for key in ("VERDANT_CAVERN", "MELEMELE_MEADOW", "SEAWARD_CAVE"):
    open_ = sum(r.count(".") + r.count('"') for r in _tm[key]["art"])
    check(open_ > 200, f"{key}: {open_} open tiles from the game's floor and walls")

print(f"\n##### {len(fails)} failures")
