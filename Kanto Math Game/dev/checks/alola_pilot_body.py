# Alola's walkable pilot (11-30, being built): Ultra Moon's own walk area and 3D scenes (alola_geo.json, assets/sm_3d).
# So far: Iki Town walks, drawn live by Ultra Moon's own models with Jordan's camera (questions/ALOLA.md 12).
# Screenshots: dev/checks/out/alola_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_pilot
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

print("1) the maps: Ultra Moon's own walk area, drawn by its own 3D scenes")
for key in ("IKI_TOWN", "ALOLA_ROUTE_1"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key
          and _os.path.exists("assets/sm_3d/A_%s.npz" % key),
          f"{key}: world {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, its scene {pic}")
from src.dungeon import live3d as _l3
_sc = _l3.scene_of(g, "sm_ground/A_IKI_TOWN.png", at=(0, 0))
check(_sc is not None and list(_sc.cam)[:3] == [52.0, 22.0, 30.0], "Iki Town draws from Ultra Moon's own 3D scene, with Jordan's camera A")
_open = sum(r.count(".") + r.count('"') for r in _tm["IKI_TOWN"]["art"])
check(_open > 1000, f"Iki Town's walk area from the game's floor and walls ({_open} open tiles)")

print("2) walking Iki Town")
t = town("IKI_TOWN", (48, 48), face=(0, -1))
check(isinstance(t, _WTS) and t.area_key == "IKI_TOWN" and t.own_map, f"in Iki Town on its own map ({type(t).__name__})")
if isinstance(t, _WTS):
    start = tuple(t.player)
    for _ in range(6):
        t.step(0, -1); settle(20)
    check(tuple(t.player) != start, f"you walk north from the Route 1 gate ({start} -> {tuple(t.player)})")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_01_iki_town.png")
    t.player = (34, 28); t.anim = 0; settle(10); t.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/alola_02_iki_plaza.png")
    _sc_ok = t._live() is not None
    check(_sc_ok, "the walker draws Iki Town live (ground under every open tile), not the flat tiles")

print("3) south through the gate onto Route 1")
_iki = _tm["IKI_TOWN"]
gate = next((x, y) for y, r in enumerate(_iki["art"]) for x, c in enumerate(r) if c == "v")
_to = _iki["edge_to"]["%d,%d" % gate]
t = town("IKI_TOWN", (gate[0], gate[1] - 1), face=(0, 1))
t.step(0, 1); settle(40); t.step(0, 1); settle(60)
t = g.current_state
check(getattr(t, "area_key", None) == "ALOLA_ROUTE_1", f"Iki Town's south gate leads onto Route 1 ({getattr(t, 'area_key', None)}, {getattr(t, 'player', None)}, edge_to {_to})")
if getattr(t, "area_key", None) == "ALOLA_ROUTE_1":
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_03_route1.png")

print("4) the rooms: the file's own interiors behind the doors")
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
check(set(_tm["IKI_TOWN"].get("rooms", {})) >= {"hala", "hala_40", "hala_41", "hala_42", "house_43", "house_44", "house_45"},
      f"Iki Town's rooms ({sorted(_tm['IKI_TOWN'].get('rooms', {}))})")
check(set(_tm["ALOLA_ROUTE_1"].get("rooms", {})) >= {"home", "home_37", "home_38", "lab", "lab_b1", "house_35"},
      f"Route 1's rooms ({sorted(_tm['ALOLA_ROUTE_1'].get('rooms', {}))})")
for _k, _r in (("IKI_TOWN", "hala"), ("IKI_TOWN", "house_44")):
    t = town(_k, (1, 1), room=_r)
    check(getattr(t, "room", None) == _r and t._live() is not None, f"{_k} {_r}: walked inside, live from its own scene")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_04_{_r}.png")

print(f"\n##### {len(fails)} failures")
