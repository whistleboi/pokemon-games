# Paldea's live 3D view, quick (F14, 12-12; the region checklist's live 3D line, made as galar_live3d_quick): every walked
# map and room has its own scene from Scarlet's models; then one map per camera kind - a town, a field, a sea map, a cave,
# the Terarium, a room - has its scene under every tile you walk and shows ground, not sky, round you facing all four ways.
#   bash dev/checks/run.sh paldea_live3d
import json
import os
import numpy as _np
from src.dungeon import live3d as _l3
from src.world import third_cam as _t3

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
P = g.loader.area_data["STORY_PROGRESSION"]
PALDEA = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA" and k in T]
WALK = set('."s/^v<>oNw=')
pic = lambda m: (m.get("roofs") or {}).get("_picture") or {}


def scene(m):
    return _l3.scene_of(g, pic(m)["f"], pic(m).get("at"))


print("1) every walked map and room has its scene")
parts = [(k, T[k]) for k in PALDEA] + [(f"{k}/{r}", m) for k in PALDEA for r, m in (T[k].get("rooms") or {}).items()]
parts = [p for p in parts if "/shrine_" not in p[0]]   # (the four shrines' insides are our own cave rooms: Scarlet has none)
none = [k for k, m in parts if not os.path.isfile("assets/3d/paldea/" + os.path.splitext(os.path.basename(str(pic(m).get("f"))))[0] + ".npz")]
check(len(parts) > 190 and not none, f"{len(parts)} maps and rooms, each with its scene ({none[:8] or 'all'})")

print("2) one map per camera kind")
os.makedirs("dev/checks/out", exist_ok=True)
WAYS = {"n": (0, -1), "e": (1, 0), "s": (0, 1), "w": (-1, 0)}
for key, room, most in (("PALDEA_ARTAZON", None, 0.1), ("PALDEA_AREA_THREE", None, 0.3), ("PALDEA_EAST_SEA_1", None, 0.1),
                        ("TORCHLIT_LABYRINTH", None, 0.35), ("SAVANNA_BIOME", None, 0.1), ("PALDEA_LEAGUE", "elite", 0.5)):
    m = T[key]["rooms"][room] if room else T[key]
    name = key + (" " + room if room else "")
    sc = scene(m)
    if sc is None:
        check(False, f"{name}: no scene")
        continue
    H, W = len(m["art"]), len(m["art"][0])
    tiles = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in WALK]
    pre = getattr(sc, "_pre", {}).get("pre_wh")
    if pre is not None:
        low = sum(1 for x, y in tiles if not pre[y, x] == pre[y, x])
        check(pre.shape == (H, W) and low <= len(tiles) * 0.005, f"{name}: a height under every tile you walk ({len(tiles)}; without {low})")
        near = lambda t: float(pre[t[1], t[0]])
        tiles = [t for t in tiles if pre[t[1], t[0]] == pre[t[1], t[0]]]
    else:
        near = lambda t: sc.ground_at(*t) or 0.0
    # (F13 12-12: a tile whose floor the scene draws - a cave's few walked tiles with nothing drawn at their height keep the rock
    #  over them, and its middle can't be one of those: SKIPPED_TO_VERIFY F13)
    _mid = sorted(tiles, key=lambda p: (p[0] - W / 2) ** 2 + (p[1] - H / 2) ** 2)
    x, y = next((t for t in _mid[:400] if abs((sc.ground_at(t[0], t[1], near(t)) or -1e9) - near(t)) < 1.5), _mid[0])
    bad = []
    for wn, f in WAYS.items():
        cam = _l3.play_cam(x + 0.5, near((x, y)), y + 0.5, sc, _t3.goal(f), **({"indoor": True} if room else {}))
        shot = sc.render((640, 360), cam, backdrop=False)
        pygame.image.save(shot, f"dev/checks/out/paldea_{key.lower()}_{wn}.png")
        a = pygame.surfarray.array3d(shot)[:, 162:].reshape(-1, 3)
        sky = float(((_np.abs(a - _np.array([150, 190, 235])).sum(1) < 30) | (_np.abs(a - _np.array(_l3.GAP)).sum(1) < 12)).mean())
        if sky > most:
            bad.append((wn, round(sky, 2)))
    check(not bad, f"{name}: from its middle {(x, y)}, ground round you facing all four ways ({bad or 'all'})")

print(f"\n##### {len(fails)} failures")
