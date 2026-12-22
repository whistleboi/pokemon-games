# Kanto's Town Map painted in Hisui's style: LGPE's Kanto (its own artwork's shape and landmarks) painted as Legends: Arceus's map,
# built by dev/builders/painted_map.py (painted_maps/kanto.py). From a Kanto save (read, never written): the map opens painted and smooth,
# every point stands on its own town, pointing names a place, Fly picks a town you've been to, the roamers' spots are on it.
#   bash dev/checks/run.sh kanto_painted_map
import glob
import json
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import region_map as rm
from src.states.overworld.walk_town import WalkTownState
from src.world import roamers
SHOTS = os.path.join(S, "kanto_painted_map")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True


def frame(n=1):
    for _ in range(n):
        g._frame()


def ready(n=240):
    for _ in range(n):
        frame(); g.state_changed_at = -10**6
        if type(g.current_state).__name__ in ("WalkTownState", "DungeonState") and getattr(g, "area_wipe", None) is None:
            if g.pad.walking():
                return True
            if g.pad._text() is not None:
                g.keyboard._select()
    return False


def move(pos):
    pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0))); frame()


def tap(pos):
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)); frame()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos)); frame()


def shot(n):
    frame(2); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def town_map(back, fly=False):
    m = rm.RegionMapState(g, back, fly=fly); g.change_state(m)
    for _ in range(30):
        frame()
    g.state_changed_at = -10**6
    return m


def saves_dir():
    d = os.path.abspath(os.getcwd())
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "kanto_handoff")):
            return os.path.join(d, "kanto_handoff", "playthrough_saves")
        d = os.path.dirname(d)
    return None


def load(suite, mid):
    found = sorted(glob.glob(os.path.join(saves_dir() or "", suite, mid + ".*.json")), key=os.path.getmtime)
    if not found:
        return None
    sv = json.load(open(found[-1], encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name, g.player_character = sv["player"]
    return os.path.basename(found[-1])


print("1) The entry: the painted picture, every point on it")
e = rm.map_data(g)["region_maps"]["KANTO"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("kanto_painted.jpg") and (W, H) == (1920, 1272), f"Kanto's map is the painting ({e['file']}, {W}x{H})")
towns = ["PALLET_TOWN", "VIRIDIAN_CITY", "PEWTER_CITY", "CERULEAN_CITY", "VERMILLION_CITY", "LAVENDER_TOWN",
         "CELADON_CITY", "SAFFRON_CITY", "FUCHSIA_CITY", "CINNABAR_ISLAND", "INDIGO_PLATEAU"]
check(all(t in e["points"] for t in towns) and len(e["points"]) == 56, f"every town and place has its point ({len(e['points'])})")
off = [k for k, (x, y) in e["points"].items() if not (0 <= x < W and 0 <= y < H)]
check(not off, f"all on the picture {off}")


def sandy(x, y):   # (a town stands on its sandy clearing: warm, light)
    r, gg, b = pic.get_at((max(0, min(W - 1, x)), max(0, min(H - 1, y))))[:3]
    return r > 170 and r > b + 40


bare = [t for t in towns[:10] if not any(sandy(e["points"][t][0] + dx, e["points"][t][1] + dy) for dx in (-30, 0, 30) for dy in (-10, 0, 20))]
check(not bare, f"each town's point on its own houses' clearing {bare}")
kr = [k for k in roamers.MAP_AT if k.startswith("KANTO_ROUTE_")]
off = [k for k in kr if not (0 <= roamers.MAP_AT[k][0] < W and 0 <= roamers.MAP_AT[k][1] < H)]
check(len(kr) == 24 and not off, f"the roamers' 24 route spots on the painting {off}")
near = sorted(kr, key=lambda k: abs(roamers.MAP_AT[k][0] - e["points"]["PALLET_TOWN"][0]) + abs(roamers.MAP_AT[k][1] - e["points"]["PALLET_TOWN"][1]))
check(near[0] in ("KANTO_ROUTE_1", "KANTO_ROUTE_21"), f"Route 1 or 21's spot by Pallet, as the trail runs ({near[0]})")

import importlib.util as iu
spec = iu.spec_from_file_location("painted_kanto", os.path.join(g.assets.assets_dir, "..", "dev", "builders", "painted_maps", "kanto.py"))
data = iu.module_from_spec(spec); spec.loader.exec_module(data)
KK = W / (data.ART[0] + data.ML + data.MR)
trails = [[((x + data.ML) * KK, (y + data.MT) * KK) for x, y in t] for t in data.ROUTES + data.SEA_ROUTES]


def from_trail(p):
    best = 1e9
    for t in trails:
        for (ax, ay), (bx, by) in zip(t, t[1:]):
            dx, dy = bx - ax, by - ay
            u = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / ((dx * dx + dy * dy) or 1)))
            best = min(best, ((p[0] - ax - u * dx) ** 2 + (p[1] - ay - u * dy) ** 2) ** .5)
    return best


off = [k for k, p in e["points"].items() if k.startswith("KANTO_ROUTE_") and max(from_trail(p), from_trail(roamers.MAP_AT.get(k, p))) > 6]
check(not off, f"each route's point, and its roamers' spot, on a drawn trail {off}")

print("2) From a save: the map opens painted, pointing and Fly")
name = load("kanto_playthrough", "k_ssanne")
check(name is not None, f"a Kanto save loads ({name})")
story = g.story_manager
story.current_area_key = "VERMILLION_CITY"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "KANTO" and m.map_img is not None, f"the Town Map opens on Kanto ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
pt = lambda k: (round(m.map_rect.x + e["points"][k][0] * m.scale), round(m.map_rect.y + e["points"][k][1] * m.scale))
from src.states import map_names
from src.ui import book
said = map_names.place(g, e, m.map_rect, m.scale)
check(os.path.isfile(os.path.join(g.assets.assets_dir, "fonts", "Fondamento-Regular.ttf")) and ("Fondamento-Regular.ttf", map_names.SIZE["city"]) in book._FONTS, "the names in Fondamento, written by the game")
want = [l for l in e["labels"] if not l[4] or g.story_manager.story_flags.get(f"visited_{l[4]}")]
check(len(said) == len(want) >= 20 and "Celadon City" in [l[0] for l in want], f"every name on the map ({len(said)})")
bodies = [r.inflate(-8, -10) for _i, r in said]
over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])]
check(not over and all(m.map_rect.contains(r) for _i, r in said), f"no name over another, none off the map {over}")
every = {f"visited_{k}": True for k in e["points"]}   # (late in the game, a marker on every place: still each name by its own town)
kept = dict(g.story_manager.story_flags)
g.story_manager.story_flags.update(every)
said = map_names.place(g, e, m.map_rect, m.scale)
tn = [l for l in e["labels"] if l[3] in ("city", "town")]
at_ = {l[0]: map_names.home(l, m.map_rect, m.scale) for l in tn}
lost = [n for n, p in at_.items() if min(at_, key=lambda o: map_names.far(map_names.NAMED[n], at_[o])) != n]
bodies = [r.inflate(-8, -10) for _i, r in said]
over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])]
check(not lost and not over, f"every place visited: each town's name nearest its own town, none over another {lost} {over}")
g.story_manager.story_flags.clear()
g.story_manager.story_flags.update(kept)
move(pt("CELADON_CITY"))
check(m.hover == "CELADON_CITY", f"Celadon under the pointer ({m.hover})")
shot("kanto_town_map")
tap(pt("VERMILLION_CITY"))
check(m.selected == "VERMILLION_CITY", f"a tap picks Vermilion ({m.selected})")
f = town_map(w, fly=True)
been = [t for t in towns if t in f.flyable]
check("PALLET_TOWN" in been, f"Fly: towns you've been to {been}")
tap(pt(been[0]))
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown ({f.selected})")
nope = [t for t in towns if t not in f.flyable]
if nope:
    tap(pt(nope[0]))
    check(f.selected == nope[0] and not f.btn_fly.visible, f"{nope[0]} (not been): seen up close, no FLY ({f.selected})")
shot("kanto_fly")

print(f"##### {fails} failures")
