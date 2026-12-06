# Galar's live 3D maps (12-06, galar-2): Pokemon Shield's own ground, models and rooms, drawn live.
# The scenes are assets/sw_3d/G_<PLACE>.npz and the walk grids dev/builders/town_maps/galar_geo.json, both written by
# kanto_handoff/galar_rom_tools/galar_import.py from Jordan's own file (2 m a tile outdoors, 1 m in rooms). The map
# tables come from the shared dev/checks/maps3d_lib.py (one line a batch: _field_batch, _rooms); this file adds only the
# scene format and camera B. Screenshot: dev/checks/out/galar_postwick_camB.png. Glue after harness_head.py:
#   bash dev/checks/run.sh galar_live3d
import json
import numpy as _np
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.dungeon import live3d as _l3

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_geo = json.load(open("dev/builders/town_maps/galar_geo.json", encoding="utf-8"))
M3D_SCENES = "sw_ground"
exec(open("dev/checks/maps3d_lib.py", encoding="utf-8").read())

print("1) the scene format and camera B (Postwick)")
_pw = _geo["POSTWICK"]
_d = _np.load("assets/sw_3d/G_POSTWICK.npz")
check(_d["bdhc"].shape[:2] == (_pw["h"], _pw["w"]) and tuple(_d["cam"][:3]) == (58, 28, 30),
      f"G_POSTWICK: its floor is the map's size ({_pw['w']} x {_pw['h']}) and it carries camera B")
_sc = _scene(_pw)
_x, _y = next((x, y) for y, r in enumerate(_pw["rows"]) for x, c in enumerate(r) if c == "." and x > _pw["w"] // 2)
_cam = _l3.follow(_x + 0.5, float(_sc.bdhc[_y, _x, 0]), _y + 0.5, 58.0, 28.0, 0.0, 30.0)
_cam["clip"] = (0.5, 400.0)
_pic = _sc.render((640, 360), _cam)
os.makedirs("dev/checks/out", exist_ok=True)
pygame.image.save(_pic, "dev/checks/out/galar_postwick_camB.png")
_a = pygame.surfarray.array3d(_pic).reshape(-1, 3)
_sky = float((_np.abs(_a - _np.array([150, 190, 235])).sum(1) < 30).mean())
_green = float(((_a[:, 1] > _a[:, 0]) & (_a[:, 1] > _a[:, 2])).mean())
check(_sky < 0.2 and _green > 0.3, f"camera B over Postwick draws ground, not sky ({_green:.0%} green, {_sky:.0%} sky)")

print("2) the pilot (a_0101): Postwick, Route 1, Wedgehurst and their rooms")
_field_batch("a_0101", 3, 2, least=150)   # (2 m maps cut small: Postwick 190 open, Route 1 170 - raise it if the cuts grow)
_rooms([("PLAYER_HOUSE", "POSTWICK"), ("HOP_HOUSE", "POSTWICK"), ("HOP_HOUSE_2F", "HOP_HOUSE"),
        ("WEDGEHURST_LAB", "WEDGEHURST"), ("WEDGEHURST_CENTER", "WEDGEHURST"), ("WEDGEHURST_STATION", "WEDGEHURST"),
        ("WEDGEHURST_BOUTIQUE", "WEDGEHURST"), ("WEDGEHURST_HOUSE_1", "WEDGEHURST"), ("WEDGEHURST_HOUSE_2", "WEDGEHURST")])

print(f"\n##### {len(fails)} failures")
